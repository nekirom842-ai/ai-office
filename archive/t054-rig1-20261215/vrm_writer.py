"""T054: minimal VRM 1.0 (glTF 2.0 binary + VRMC_vrm) writer for one skinned mesh.

Used from build_rig.py inside Blender (no VRM add-on needed). Everything is written
explicitly so the rest pose is exactly the T-pose with identity bone rotations:
  - nodes: [0] mesh node (skinned), [1] "Armature" root, [2..] humanoid bones (translation only)
  - Blender (x, y, z) -> glTF (x, z, -y): Blender front -Y becomes glTF +Z (VRM 1.0 forward)
  - expressions = textureTransformBinds on the screen material (atlas 4 x 2 cells)
"""

import json
import struct

import numpy as np

VRM_FINGERS = ["ThumbMetacarpal", "ThumbProximal", "ThumbDistal"] + [
    f"{f}{s}" for f in ("Index", "Middle", "Ring", "Little") for s in ("Proximal", "Intermediate", "Distal")]


def to_gl(a):
    a = np.asarray(a, dtype=np.float64)
    return np.stack([a[..., 0], a[..., 2], -a[..., 1]], axis=-1)


class GLB:
    def __init__(self):
        self.bin = bytearray()
        self.views, self.accessors = [], []

    def view(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        off = len(self.bin)
        self.bin += data
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            v["target"] = target
        self.views.append(v)
        return len(self.views) - 1

    def acc(self, arr, ctype, typ, target=None, minmax=False, normalized=False):
        arr = np.ascontiguousarray(arr)
        vi = self.view(arr.tobytes(), target)
        count = arr.shape[0]
        a = {"bufferView": vi, "componentType": ctype, "count": int(count), "type": typ}
        if normalized:
            a["normalized"] = True
        if minmax:
            flat = arr.reshape(count, -1)
            a["min"] = [float(x) for x in flat.min(axis=0)]
            a["max"] = [float(x) for x in flat.max(axis=0)]
        self.accessors.append(a)
        return len(self.accessors) - 1


def mesh_arrays(ob, bone_names):
    """Per-corner dedup of the (rest pose) mesh. Returns gl arrays + per-material index lists."""
    me = ob.data
    me.calc_loop_triangles()
    nt, nl, nv = len(me.loop_triangles), len(me.loops), len(me.vertices)
    tri_loops = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tri_loops)
    tri_mat = np.empty(nt, np.int32)
    me.loop_triangles.foreach_get("material_index", tri_mat)
    lv = np.empty(nl, np.int32)
    me.loops.foreach_get("vertex_index", lv)
    cn = np.empty(nl * 3, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    cn = cn.reshape(nl, 3)
    uv = np.empty(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(nl, 2)
    co = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)

    key = np.column_stack([lv.astype(np.int64), np.round(cn * 1e4).astype(np.int64),
                           np.round(uv * 1e6).astype(np.int64)])
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    vidx = lv[first]

    # skin weights (top 4 per vertex)
    gi2b = {}
    for g in ob.vertex_groups:
        if g.name in bone_names:
            gi2b[g.index] = bone_names.index(g.name)
    W = np.zeros((nv, len(bone_names)), np.float32)
    for v in me.vertices:
        for g in v.groups:
            b = gi2b.get(g.group)
            if b is not None:
                W[v.index, b] += g.weight
    order = np.argsort(-W, axis=1)[:, :4]
    wt = np.take_along_axis(W, order, axis=1)
    s = wt.sum(axis=1, keepdims=True)
    if (s <= 0).any():
        raise RuntimeError(f"{int((s <= 0).sum())} vertices without weights")
    wt /= s
    order[wt == 0] = 0

    pos = to_gl(co[vidx]).astype(np.float32)
    nrm = to_gl(cn[first]).astype(np.float32)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-8)
    tex = uv[first].copy()
    tex[:, 1] = 1.0 - tex[:, 1]
    prims = {}
    tris = inv[tri_loops].reshape(nt, 3)
    for m in sorted(set(tri_mat.tolist())):
        prims[m] = tris[tri_mat == m].astype(np.uint32).ravel()
    return dict(pos=pos, nrm=nrm, uv=tex.astype(np.float32), joints=order[vidx].astype(np.uint8),
                weights=wt[vidx].astype(np.float32), prims=prims, tris=nt)


def write_vrm(path, ob, bones, materials, images, expressions, meta, screen_material=1):
    """bones: list of (vrm_name, head_xyz_blender, parent_name or None) in parent-first order.
    materials: list of dicts {name, kind: 'pbr'|'unlit', base: image idx, mr: image idx or None}.
    images: list of (name, png_bytes, sampler 'repeat'|'clamp').
    expressions: list of (name, (offset_u, offset_v)) applied to screen_material.
    """
    names = [b[0] for b in bones]
    M = mesh_arrays(ob, names)
    g = GLB()
    ARR, ELEM = 34962, 34963
    attrs = {
        "POSITION": g.acc(M["pos"], 5126, "VEC3", ARR, minmax=True),
        "NORMAL": g.acc(M["nrm"], 5126, "VEC3", ARR),
        "TEXCOORD_0": g.acc(M["uv"], 5126, "VEC2", ARR),
        "JOINTS_0": g.acc(M["joints"], 5121, "VEC4", ARR),
        "WEIGHTS_0": g.acc(M["weights"], 5126, "VEC4", ARR),
    }
    prims = [{"attributes": attrs, "indices": g.acc(idx, 5125, "SCALAR", ELEM), "material": m, "mode": 4}
             for m, idx in M["prims"].items()]

    heads = {b[0]: to_gl(np.array(b[1])) for b in bones}
    nodes = [{"name": ob.name, "mesh": 0, "skin": 0}, {"name": "Armature", "children": []}]
    nid = {}
    for i, (n, _, _) in enumerate(bones):
        nid[n] = 2 + i
    for n, _, parent in bones:
        h = heads[n]
        t = h - (heads[parent] if parent else 0.0)
        nodes.append({"name": n, "translation": [float(x) for x in t]})
    for n, _, parent in bones:
        holder = nodes[nid[parent]] if parent else nodes[1]
        holder.setdefault("children", []).append(nid[n])
    ibm = np.zeros((len(bones), 16), np.float32)
    for i, (n, _, _) in enumerate(bones):
        m = np.eye(4, dtype=np.float32)
        m[:3, 3] = -heads[n]
        ibm[i] = m.T.ravel()  # column-major
    skin = {"joints": [nid[n] for n in names], "skeleton": nid[names[0]],
            "inverseBindMatrices": g.acc(ibm, 5126, "MAT4")}

    samplers = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497},
                {"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}]
    gl_images, textures = [], []
    for i, (iname, data, samp) in enumerate(images):
        gl_images.append({"name": iname, "mimeType": "image/png", "bufferView": g.view(bytes(data))})
        textures.append({"source": i, "sampler": 1 if samp == "clamp" else 0})
    gl_mats = []
    for m in materials:
        pbr = {"baseColorTexture": {"index": m["base"]}, "metallicFactor": 0.0, "roughnessFactor": 1.0}
        mat = {"name": m["name"], "pbrMetallicRoughness": pbr, "doubleSided": True}
        if m.get("mr") is not None:
            pbr["metallicRoughnessTexture"] = {"index": m["mr"]}
            pbr["metallicFactor"] = 1.0
        if m["kind"] == "unlit":
            mat["extensions"] = {"KHR_materials_unlit": {}}
        gl_mats.append(mat)

    custom = {}
    for name, (ou, ov) in expressions:
        custom[name] = {"isBinary": True, "overrideBlink": "none", "overrideLookAt": "none",
                        "overrideMouth": "none",
                        "textureTransformBinds": [{"material": screen_material, "scale": [1.0, 1.0],
                                                   "offset": [float(ou), float(ov)]}]}
    vrm = {
        "specVersion": "1.0",
        "meta": meta,
        "humanoid": {"humanBones": {n: {"node": nid[n]} for n in names}},
        "firstPerson": {"meshAnnotations": [{"node": 0, "type": "auto"}]},
        "expressions": {"preset": {}, "custom": custom},
    }
    gltf = {
        "asset": {"version": "2.0", "generator": "T054 build_rig.py (custom VRM 1.0 writer)"},
        "extensionsUsed": ["KHR_materials_unlit", "VRMC_vrm"],
        "extensions": {"VRMC_vrm": vrm},
        "scene": 0, "scenes": [{"nodes": [0, 1]}],
        "nodes": nodes, "meshes": [{"name": ob.name, "primitives": prims}], "skins": [skin],
        "materials": gl_mats, "textures": textures, "images": gl_images, "samplers": samplers,
        "accessors": g.accessors, "bufferViews": g.views, "buffers": [{"byteLength": 0}],
    }
    while len(g.bin) % 4:
        g.bin.append(0)
    gltf["buffers"][0]["byteLength"] = len(g.bin)
    js = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(g.bin)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, total))
        fh.write(struct.pack("<I4s", len(js), b"JSON"))
        fh.write(js)
        fh.write(struct.pack("<I4s", len(g.bin), b"BIN\x00"))
        fh.write(g.bin)
    return {"triangles": M["tris"], "vertices": len(M["pos"]), "bytes": total}
