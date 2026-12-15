"""T054 nekirrobo: rigging + VRM export + Quest/Mobile version (after v2 shape approval 2026-12-15).

Run (from workspace root, ~several minutes):
  tools\\blender\\blender.exe -b --factory-startup --python-exit-code 1 -P work\\t054-nekirrobo-3d\\build_rig.py

The mesh is rebuilt with the exact v2 functions (build_avatar_v2.py, not modified), then:
  1. humanoid armature (VRM 1.0 bone set incl. fingers + toes), procedural weights per body section
     (hard robot parts = rigid per piece, cloth = smooth blends across joints)
  2. UV unwrap + bake vertex colours -> 2048 base colour + 1024 metal/rough textures
  3. pose renders (arms down + poses)  -> renders/rig/
  4. VRM 1.0 (vrm_writer.py) + FBX (for Unity / VRChat)
  5. Quest/Mobile: decimated copy <= 7,500 tris, colours re-baked from the PC model.
     ONE material (VRChat Quest "Good" needs 1 material slot): body + screen share one texture set
     (base 2048x1024: left = body, top-right = screen glass; emission 1024x512: face atlas top-right).
     Expressions = 8 stacked screen layers switched by shape keys (blend shapes) instead of
     the PC version's texture offset (VRM morphTargetBinds / Unity blend-shape animation).
Outputs go to rig/ (v1/v2 files untouched).
"""

import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_avatar as A  # noqa: E402
import build_avatar_v2 as B  # noqa: E402
import vrm_writer as VW  # noqa: E402

OUT = os.path.join(HERE, "rig")
TEX = os.path.join(OUT, "tex")
RND = os.path.join(HERE, "renders", "rig")
for d in (OUT, TEX, RND):
    os.makedirs(d, exist_ok=True)
A.ATLAS_PATH = os.path.join(TEX, "face_atlas_1024x512.png")
V = Vector
AZ = B.AZ
QUEST_MAX = 7500
EXPR_NAMES = ["NORMAL", "BAD", "OK", "FEVER", "FUMBLE", "POISON", "DAMAGE", "BATTLE"]
AUTHOR = "ねきろむ"  # 2026-12-15 森田さん決定
LAYER_RING = 0.55   # Quest screen layer: boundary loop -> one inner ring -> centre fan (3 tris / boundary vertex)
GLASS_SRGB = 0.052  # linear 0.004 (PC glass base colour) in sRGB


# =====================================================================
# skeleton (Blender coords, metres, +X = character's LEFT, front = -Y)
# =====================================================================
def leg_x(z):
    return B.lerp(0.105, 0.098, (z - 0.15) / 0.65)


def finger_chains():
    """Left-hand finger joints, replicating build_right_side() exactly."""
    out = {}
    for fname, y, k in (("Index", -0.0335, 0.95), ("Middle", -0.011, 1.0), ("Ring", 0.0115, 0.95),
                        ("Little", 0.034, 0.80)):
        p, ang, pts = V((0.789, y, AZ)), 0.0, []
        pts.append(p.copy())
        for L in (0.036, 0.025, 0.019):
            ang += math.radians(5)
            d = V((math.cos(ang), 0, -math.sin(ang)))
            p = p + d * (0.017 + L * k)
            pts.append(p.copy())
        out[fname] = pts
    base = V((0.712, -0.046, AZ - 0.004))
    d0 = V((0.55, -0.80, -0.22)).normalized()
    pts, p = [V((0.700, -0.020, AZ - 0.002)), base.copy()], base
    for i, L in enumerate((0.031, 0.025)):
        d = Matrix.Rotation(math.radians(20 * i), 3, "Z") @ d0
        p = p + d * (0.018 + L)
        pts.append(p.copy())
    out["Thumb"] = pts
    return out


def skeleton():
    """[(name, head, tail, parent)] parent-first, VRM 1.0 humanBone names."""
    bl = [("hips", V((0, 0, 0.88)), V((0, 0, 0.98)), None),
          ("spine", V((0, 0, 0.98)), V((0, 0, 1.08)), "hips"),
          ("chest", V((0, 0, 1.08)), V((0, 0, 1.17)), "spine"),
          ("upperChest", V((0, 0, 1.17)), V((0, 0, 1.268)), "chest"),
          ("neck", V((0, 0, 1.268)), V((0, 0, B.HEAD_Z)), "upperChest"),
          ("head", V((0, 0, B.HEAD_Z)), V((0, 0, 1.70)), "neck")]
    fc = finger_chains()
    for side, s in (("left", 1), ("right", -1)):
        m = lambda v: V((v.x * s, v.y, v.z))  # noqa: E731
        bl += [(f"{side}Shoulder", m(V((0.025, 0, 1.245))), m(V((0.15, 0, AZ))), "upperChest"),
               (f"{side}UpperArm", m(V((0.15, 0, AZ))), m(V((0.46, 0, AZ))), f"{side}Shoulder"),
               (f"{side}LowerArm", m(V((0.46, 0, AZ))), m(V((0.70, 0, AZ))), f"{side}UpperArm"),
               (f"{side}Hand", m(V((0.70, 0, AZ))), m(V((0.789, 0, AZ))), f"{side}LowerArm")]
        th = fc["Thumb"]
        for i, seg in enumerate(("Metacarpal", "Proximal", "Distal")):
            par = f"{side}Hand" if i == 0 else f"{side}Thumb{('Metacarpal', 'Proximal')[i - 1]}"
            bl.append((f"{side}Thumb{seg}", m(th[i]), m(th[i + 1]), par))
        for fname in ("Index", "Middle", "Ring", "Little"):
            pts = fc[fname]
            for i, seg in enumerate(("Proximal", "Intermediate", "Distal")):
                par = f"{side}Hand" if i == 0 else f"{side}{fname}{('Proximal', 'Intermediate')[i - 1]}"
                bl.append((f"{side}{fname}{seg}", m(pts[i]), m(pts[i + 1]), par))
    for side, s in (("left", 1), ("right", -1)):
        bl += [(f"{side}UpperLeg", V((s * leg_x(0.80), 0, 0.80)), V((s * leg_x(0.46), 0, 0.46)), "hips"),
               (f"{side}LowerLeg", V((s * leg_x(0.46), 0, 0.46)), V((s * leg_x(0.10), 0, 0.10)), f"{side}UpperLeg"),
               (f"{side}Foot", V((s * 0.1055, 0, 0.10)), V((s * 0.105, -0.115, 0.03)), f"{side}LowerLeg"),
               (f"{side}Toes", V((s * 0.105, -0.115, 0.03)), V((s * 0.105, -0.18, 0.03)), f"{side}Foot")]
    return bl


def make_armature(bl):
    ad = bpy.data.armatures.new("NekiRobo_Armature")
    arm = bpy.data.objects.new("NekiRobo_Armature", ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, h, t, parent in bl:
        eb = ad.edit_bones.new(name)
        eb.head, eb.tail = h, t
        eb.roll = 0.0
        if parent:
            eb.parent = ad.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    ad.display_type = "STICK"
    return arm


# =====================================================================
# weights
# =====================================================================
def sm(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def chain(t, joints, hs, names):
    s = [1.0] + [sm(j - h, j + h, t) for j, h in zip(joints, hs)] + [0.0]
    return {n: s[k] * (1 - s[k + 1]) for k, n in enumerate(names)}


def side(x):
    return "left" if x >= 0 else "right"


def add(d, other, f=1.0):
    for k, v in other.items():
        d[k] = d.get(k, 0.0) + v * f
    return d


def w_jacket(x, y, z):
    s, ax = side(x), abs(x)
    wsp = chain(z, [0.98, 1.08, 1.17], [0.04] * 3, ["hips", "spine", "chest", "upperChest"])
    a = sm(0.10, 0.17, ax) * sm(1.12, 1.21, z)
    warm = chain(ax, [0.15], [0.035], [f"{s}Shoulder", f"{s}UpperArm"])
    return add(add({}, wsp, 1 - a), warm, a)


def w_sleeve(x, y, z):
    s, ax = side(x), abs(x)
    return chain(ax, [0.15, 0.46], [0.035, 0.03], [f"{s}Shoulder", f"{s}UpperArm", f"{s}LowerArm"])


def w_pants(x, y, z):
    s, ax = side(x), abs(x)
    w = chain(-z, [-0.80, -0.46, -0.12], [0.05, 0.04, 0.025], ["hips", f"{s}UpperLeg", f"{s}LowerLeg", f"{s}Foot"])
    c = sm(0.0, 0.06, ax)
    moved = w[f"{s}UpperLeg"] * (1 - c)
    w[f"{s}UpperLeg"] -= moved
    w["hips"] += moved
    return w


def w_shoe(x, y, z):
    s = side(x)
    t = sm(0.09, 0.13, -y)
    return {f"{s}Foot": 1 - t, f"{s}Toes": t}


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (a + ab * t - p).length


def islands(me):
    nv = len(me.vertices)
    parent = np.arange(nv)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    for a, b in ev.reshape(-1, 2):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    return np.array([find(i) for i in range(nv)])


def compute_weights(ob, part, sect, bl):
    me = ob.data
    names = [b[0] for b in bl]
    bone = {b[0]: (b[1], b[2]) for b in bl}
    nv = len(me.vertices)
    co = [v.co.copy() for v in me.vertices]
    vsect = np.zeros(nv, np.int32)
    vpart = np.zeros(nv, np.int32)
    for poly, pi, si in zip(me.polygons, part, sect):
        for vi in poly.vertices:
            vsect[vi], vpart[vi] = si, pi
    isl = islands(me)
    groups = {}
    for vi, r in enumerate(isl):
        groups.setdefault(r, []).append(vi)
    S = {n: i for i, n in enumerate(B.SECTIONS)}
    P = B.PID
    W = [None] * nv

    for r, vs in groups.items():
        sec = vsect[vs[0]]
        pts = [co[i] for i in vs]
        c = sum(pts, V()) / len(pts)
        ext = [max(p[k] for p in pts) - min(p[k] for p in pts) for k in range(3)]
        s = side(c.x)
        rigid = None
        per_vertex = None
        if sec == S["head"]:
            rigid = "head"
        elif sec == S["neck"]:
            pid = vpart[vs[0]]
            if pid in (P["copper"], P["cable_red"]):
                per_vertex = lambda x, y, z: chain(z, [1.268, 1.374], [0.015, 0.012],  # noqa: E731
                                                   ["upperChest", "neck", "head"])
            elif abs(c.x) > 0.02:  # pistons: thick lower tube on the chest, thin rod on the head
                rigid = "upperChest" if pid == P["mech"] else "head"
            elif c.z < 1.264:
                rigid = "upperChest"
            elif c.z > B.HEAD_Z - 0.012:
                rigid = "head"
            else:
                rigid = "neck"
        elif sec == S["forearms"]:
            rigid = f"{s}Hand" if abs(c.x) > 0.70 else f"{s}LowerArm"
        elif sec == S["hands"]:
            if ext[1] > 0.06:
                rigid = f"{s}Hand"
            else:
                cands = [f"{s}Hand"] + [f"{s}{f}" for f in VW.VRM_FINGERS]
                best, bs = None, 1e9
                for n in cands:
                    h, t = bone[n]
                    sc = seg_dist(c, h, t) + 0.25 * (c - (h + t) / 2).length
                    if sc < bs:
                        best, bs = n, sc
                rigid = best
        elif sec == S["jacket"]:
            per_vertex = w_jacket
        elif sec == S["sleeves"]:
            per_vertex = w_sleeve
        elif sec == S["pants"]:
            if abs(c.y) > 0.105 and abs(c.x) < 0.04:  # drawstrings
                rigid = "hips"
            else:
                per_vertex = w_pants
        elif sec == S["shoes"]:
            per_vertex = w_shoe
        elif sec == S["stripes"]:
            if c.z > 1.0:
                per_vertex = lambda x, y, z: w_jacket(x, y, z) if abs(x) < 0.17 else w_sleeve(x, y, z)  # noqa: E731
            else:
                per_vertex = w_pants
        for vi in vs:
            W[vi] = {rigid: 1.0} if rigid else per_vertex(*co[vi])

    for n in names:
        ob.vertex_groups.new(name=n)
    vg = {g.name: g for g in ob.vertex_groups}
    used = set()
    for vi, d in enumerate(W):
        tot = sum(v for v in d.values() if v > 1e-4)
        for n, w in d.items():
            if w > 1e-4:
                vg[n].add([vi], w / tot, "REPLACE")
                used.add(n)
    return used


# =====================================================================
# texture bake
# =====================================================================
def bake_material(name, mode, image=None):
    """mode 'color' (vertex colour) / 'mr' (0, roughness, metal) emission, or 'target' (image only)."""
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if mode in ("color", "mr"):
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 1.0
        if mode == "color":
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Col"
            nt.links.new(vc.outputs["Color"], em.inputs["Color"])
        else:
            met = nt.nodes.new("ShaderNodeAttribute")
            met.attribute_name = "metal"
            rough = nt.nodes.new("ShaderNodeMapRange")
            rough.inputs["To Min"].default_value = 0.62
            rough.inputs["To Max"].default_value = 0.32
            comb = nt.nodes.new("ShaderNodeCombineColor")
            nt.links.new(met.outputs["Fac"], rough.inputs["Value"])
            nt.links.new(rough.outputs["Result"], comb.inputs["Green"])
            nt.links.new(met.outputs["Fac"], comb.inputs["Blue"])
            nt.links.new(comb.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    if image is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = image
        nt.nodes.active = tex
    return mat


def new_image(name, size, noncolor=False, height=None):
    img = bpy.data.images.new(name, size, height or size, alpha=False)
    img.generated_color = (0.5, 0.5, 0.5, 1)
    if noncolor:
        img.colorspace_settings.name = "Non-Color"
    return img


def body_only_copy(ob, mat):
    dup = ob.copy()
    dup.data = ob.data.copy()
    dup.modifiers.clear()
    bpy.context.scene.collection.objects.link(dup)
    bm = bmesh.new()
    bm.from_mesh(dup.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1], context="FACES")
    bm.to_mesh(dup.data)
    bm.free()
    dup.data.materials.clear()
    dup.data.materials.append(mat)
    for p in dup.data.polygons:
        p.material_index = 0
    return dup


def select_only(*obs, active=None):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or obs[-1]


def smart_uv_body(ob, margin):
    me = ob.data
    for p in me.polygons:
        p.select = p.material_index == 0
    select_only(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def bake_emit(target_ob, image, src_ob=None, margin=8):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 1
    bk = sc.render.bake
    bk.margin = margin
    bk.use_clear = True
    if src_ob is not None:
        bk.use_selected_to_active = True
        bk.cage_extrusion = 0.012
        bk.max_ray_distance = 0.05
        select_only(src_ob, target_ob, active=target_ob)
    else:
        bk.use_selected_to_active = False
        select_only(target_ob)
    bpy.ops.object.bake(type="EMIT")


def save_image(img, path):
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()


def tex_body_material(name, base_img, mr_img):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    t1 = nt.nodes.new("ShaderNodeTexImage")
    t1.image = base_img
    t2 = nt.nodes.new("ShaderNodeTexImage")
    t2.image = mr_img
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(t1.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t2.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    return mat


def glass_uvs(ob, gw, gh):
    """Planar screen UVs (same formula as build_avatar_v2.to_object) for material-1 faces."""
    me = ob.data
    uvl = me.uv_layers.active.data
    eps, band = 0.5 / 1024, (gh / gw) / 2
    for p in me.polygons:
        if p.material_index != 1:
            continue
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            xd = co.x / B.S_HEAD
            zd = (co.z - B.HEAD_Z) / B.S_HEAD - B.ZC
            u, v = xd / gw + 0.5, zd / gh + 0.5
            uvl[li].uv = (eps + u * (0.25 - 2 * eps), 0.5 + 0.5 * (0.5 - band + v * 2 * band))


def bake_textures(ob, prefix, size, mr_size, src=None):
    """Bake base colour + metal/rough for material-0 faces of ob (from its own vertex colours,
    or from src = the PC model via selected-to-active)."""
    base = new_image(f"{prefix}_base", size)
    mr = new_image(f"{prefix}_mr", mr_size, noncolor=True)
    for img, mode in ((base, "color"), (mr, "mr")):
        tgt = body_only_copy(ob, bake_material(f"bk_{prefix}_{mode}", mode if src is None else "target", img))
        s = None
        if src is not None:
            s = body_only_copy(src, bake_material(f"bk_s_{prefix}_{mode}", mode))
        bake_emit(tgt, img, s, margin=max(4, size // 256))
        for o in (tgt, s):
            if o is not None:
                bpy.data.objects.remove(o, do_unlink=True)
    save_image(base, os.path.join(TEX, f"{prefix}_basecolor_{size}.png"))
    save_image(mr, os.path.join(TEX, f"{prefix}_metalrough_{mr_size}.png"))
    return base, mr


# =====================================================================
# posing + renders
# =====================================================================
def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def rot(arm, name, axis, deg):
    """Rotate a pose bone about a world axis through its head (call distal -> proximal)."""
    pb = arm.pose.bones[name]
    m = pb.matrix.copy()
    h = m.translation.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, V(axis)) @ Matrix.Translation(-h) @ m
    bpy.context.view_layer.update()


def curl(arm, s, amounts, thumb=(10, 10, 10)):
    """amounts = (proximal, intermediate, distal) degrees for the 4 fingers; palm-down T-pose frame."""
    side_ = "left" if s > 0 else "right"
    for f in ("Index", "Middle", "Ring", "Little"):
        for seg, a in zip(("Distal", "Intermediate", "Proximal"), amounts[::-1]):
            rot(arm, f"{side_}{f}{seg}", (0, s, 0), a)
    for seg, a in zip(("Distal", "Proximal", "Metacarpal"), thumb[::-1]):
        rot(arm, f"{side_}Thumb{seg}", (s * 0.3, 0.2, -1.0), -a * s)


def pose_relaxed(arm, s, down=68, elbow=12):
    side_ = "left" if s > 0 else "right"
    curl(arm, s, (12, 16, 12))
    rot(arm, f"{side_}LowerArm", (0, 0, 1), -s * elbow)
    rot(arm, f"{side_}UpperArm", (0, 1, 0), s * (down - 6))
    rot(arm, f"{side_}Shoulder", (0, 1, 0), s * 6)


def apply_pose(arm, name):
    reset_pose(arm)
    if name == "rest":
        pose_relaxed(arm, 1)
        pose_relaxed(arm, -1)
    elif name == "wave":
        pose_relaxed(arm, 1)
        curl(arm, -1, (2, 2, 2), thumb=(0, 0, 0))
        rot(arm, "rightHand", (0, 1, 0), 10)
        rot(arm, "rightLowerArm", (0, 1, 0), 75)
        rot(arm, "rightLowerArm", (0, 0, 1), -15)
        rot(arm, "rightUpperArm", (0, 1, 0), 15)
        rot(arm, "rightUpperArm", (0, 0, 1), 20)
        rot(arm, "head", (0, 1, 0), -8)
        rot(arm, "neck", (0, 1, 0), -4)
    elif name == "flex":  # both arms up, fists
        for s in (1, -1):
            side_ = "left" if s > 0 else "right"
            curl(arm, s, (80, 85, 60), thumb=(15, 35, 35))
            rot(arm, f"{side_}LowerArm", (0, 1, 0), -s * 95)
            rot(arm, f"{side_}UpperArm", (0, 1, 0), s * 5)
        rot(arm, "spine", (1, 0, 0), -4)
    elif name == "walk":
        pose_relaxed(arm, 1, down=72, elbow=25)
        pose_relaxed(arm, -1, down=72, elbow=8)
        rot(arm, "leftUpperArm", (1, 0, 0), 18)   # left arm back
        rot(arm, "rightUpperArm", (1, 0, 0), -22)  # right arm forward
        rot(arm, "rightLowerLeg", (1, 0, 0), 30)
        rot(arm, "rightUpperLeg", (1, 0, 0), 18)   # right leg back
        rot(arm, "leftLowerLeg", (1, 0, 0), 8)
        rot(arm, "leftUpperLeg", (1, 0, 0), -24)   # left leg forward
        rot(arm, "rightFoot", (1, 0, 0), -10)
        rot(arm, "spine", (0, 0, 1), 5)
        rot(arm, "head", (0, 0, 1), -5)
    elif name == "point":  # right arm pointing forward, index out; left hand on hip-ish
        side_ = "right"
        curl(arm, -1, (0, 0, 0), thumb=(10, 30, 30))
        for f in ("Middle", "Ring", "Little"):
            for seg, a in (("Distal", 60), ("Intermediate", 85), ("Proximal", 80)):
                rot(arm, f"{side_}{f}{seg}", (0, -1, 0), a)
        rot(arm, "rightUpperArm", (0, 0, 1), 80)  # -X arm swings to the front (-Y)
        rot(arm, "rightUpperArm", (0, 1, 0), -5)
        pose_relaxed(arm, 1, down=60, elbow=70)
        rot(arm, "head", (0, 0, 1), -12)
    bpy.context.view_layer.update()


def stamp_grid(files, out, cols, labels=None):
    imgs = [B.load_px(f) for f in files]
    h, w = imgs[0].shape[:2]
    rows = (len(imgs) + cols - 1) // cols
    grid = np.ones((rows * h, cols * w, 4), np.float32)
    for i, a in enumerate(imgs):
        r, c = divmod(i, cols)
        grid[r * h:(r + 1) * h, c * w:(c + 1) * w] = a[:h, :w]
    B.save_px(grid, out)


def render_set(arm, ob_list, sc, cam, tag):
    P = lambda n: os.path.join(RND, n)  # noqa: E731
    body_c = V((0, 0.0, 0.86))
    shoot = A.shoot
    apply_pose(arm, "rest")
    shoot(sc, cam, P(f"{tag}_rest_front.png"), body_c, V((0, -5, 0)), True, scale=1.95, res=(900, 1000))
    shoot(sc, cam, P(f"{tag}_rest_threequarter.png"), body_c, V((2.9, -3.8, 0.5)), False, lens=60, res=(900, 1100))
    shoot(sc, cam, P(f"{tag}_rest_side.png"), body_c, V((5, 0, 0)), True, scale=1.95, res=(900, 1000))
    shoot(sc, cam, P(f"{tag}_rest_back.png"), body_c, V((0, 5, 0)), True, scale=1.95, res=(900, 1000))
    files = [P(f"{tag}_rest_{n}.png") for n in ("front", "side", "back")]
    stamp_grid(files, P(f"{tag}_rest_3view.png"), 3)
    return files


def render_poses(arm, sc, cam, tag):
    P = lambda n: os.path.join(RND, n)  # noqa: E731
    files = []
    for name, off, tgt in (("wave", (2.6, -4.2, 0.4), (0, 0, 0.92)), ("flex", (1.8, -4.6, 0.4), (0, 0, 0.92)),
                           ("walk", (4.0, -2.9, 0.4), (0, 0, 0.86)), ("point", (-3.2, -3.6, 0.4), (0, 0, 0.9))):
        apply_pose(arm, name)
        f = P(f"{tag}_pose_{name}.png")
        A.shoot(sc, cam, f, V(tgt), V(off), False, lens=60, res=(800, 1000))
        files.append(f)
    stamp_grid(files, P(f"{tag}_poses_grid.png"), 4)
    apply_pose(arm, "flex")
    A.shoot(sc, cam, P(f"{tag}_hand_fist.png"), arm.pose.bones["leftHand"].head + V((0, 0, 0.02)),
            V((0.35, -0.55, 0.1)), False, lens=60, res=(800, 800))
    apply_pose(arm, "point")
    A.shoot(sc, cam, P(f"{tag}_hand_point.png"), arm.pose.bones["rightHand"].head + V((0, -0.05, 0)),
            V((-0.45, -0.45, 0.2)), False, lens=60, res=(800, 800))
    reset_pose(arm)
    return files


def render_eevee(sc):
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"


# =====================================================================
# export
# =====================================================================
def meta(suffix):
    return {
        "name": f"NekiRobo ({suffix})", "version": "T054-rig1 2026-12-15",
        "authors": [AUTHOR],
        "licenseUrl": "https://vrm.dev/licenses/1.0/",
        "avatarPermission": "onlyAuthor", "allowExcessivelyViolentUsage": False,
        "allowExcessivelySexualUsage": False, "commercialUsage": "personalNonProfit",
        "allowPoliticalOrReligiousUsage": False, "allowAntisocialOrHateUsage": False,
        "creditNotation": "required", "allowRedistribution": False, "modification": "prohibited",
    }


def export_vrm_quest(path, ob, bl, base_png, mr_png, emit_png):
    rd = lambda p: open(p, "rb").read()  # noqa: E731
    images = [("quest_basecolor", rd(base_png), "repeat"), ("quest_metalrough", rd(mr_png), "repeat"),
              ("quest_emission", rd(emit_png), "repeat")]
    mats = [{"name": "NekiRobo_Quest", "kind": "pbr", "base": 0, "mr": 1, "emissive": 2}]
    mexpr = [("NORMAL", [])] + [(n, [n]) for n in EXPR_NAMES[1:]]
    bones = [(n, h, p) for n, h, _, p in bl]
    return VW.write_vrm(path, ob, bones, mats, images, [], meta("Quest"), screen_material=0,
                        morph_expressions=mexpr)


def export_vrm(path, ob, bl, base_png, mr_png, atlas_png, suffix):
    rd = lambda p: open(p, "rb").read()  # noqa: E731
    images = [("body_basecolor", rd(base_png), "repeat"), ("body_metalrough", rd(mr_png), "repeat"),
              ("face_atlas", rd(atlas_png), "clamp")]
    mats = [{"name": "NekiRobo_Body", "kind": "pbr", "base": 0, "mr": 1},
            {"name": "NekiRobo_Screen", "kind": "unlit", "base": 2}]
    expr = [(n, (0.25 * (i % 4), 0.5 * (i // 4))) for i, n in enumerate(EXPR_NAMES)]
    bones = [(n, h, p) for n, h, _, p in bl]
    return VW.write_vrm(path, ob, bones, mats, images, expr, meta(suffix), screen_material=1)


def export_fbx(path, arm, ob):
    reset_pose(arm)
    select_only(arm, ob, active=arm)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"},
                             add_leaf_bones=False, bake_anim=False, path_mode="COPY", embed_textures=True,
                             mesh_smooth_type="FACE", use_armature_deform_only=True)


def tri_count(ob, eval_=True):
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh() if eval_ else ob.data
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    if eval_:
        ob.evaluated_get(dg).to_mesh_clear()
    return n


# =====================================================================
# Quest / Mobile
# =====================================================================
def make_quest(ob, arm, gw, gh):
    low = ob.copy()
    low.data = ob.data.copy()
    low.name = low.data.name = "NekiRobo_Quest"
    bpy.context.scene.collection.objects.link(low)
    for m in list(low.modifiers):
        low.modifiers.remove(m)
    # drop tiny pieces (screws, button caps...) - their look comes back through the texture bake
    me = low.data
    isl = islands(me)
    pts = {}
    for v in me.vertices:
        pts.setdefault(isl[v.index], []).append(v.co)
    small = set()
    for r, ps in pts.items():
        diag = (V([max(p[k] for p in ps) for k in range(3)]) - V([min(p[k] for p in ps) for k in range(3)])).length
        if diag < 0.014:
            small.add(r)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(len(bm.verts)) if isl[i] in small], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    removed = len(small)
    # symmetric collapse decimation, ratio searched so the result is just under the limit
    dec = low.modifiers.new("Decimate", "DECIMATE")
    dec.use_collapse_triangulate = True
    dec.use_symmetry = True
    dec.symmetry_axis = "X"
    base_tris = tri_count(low, eval_=False)
    ratio = (QUEST_MAX - 1500) / base_tris
    for _ in range(10):
        dec.ratio = ratio
        n = final_quest_tris(low)
        if QUEST_MAX - 250 <= n <= QUEST_MAX - 20:
            break
        ratio *= (QUEST_MAX - 120) / n
    select_only(low)
    bpy.ops.object.modifier_apply(modifier="Decimate")
    try:
        low.data.set_sharp_from_angle(angle=math.radians(38))
    except Exception as e:  # noqa: BLE001
        print("sharp:", e)
    mod = low.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    low.parent = arm
    return low, removed


def final_quest_tris(low):
    """Triangle count after the screen faces are replaced by 8 layers of 3 tris per boundary vertex."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = low.evaluated_get(dg).to_mesh()
    tris = scr = 0
    sv, bv = set(), set()
    for p in me.polygons:
        k = len(p.vertices) - 2
        tris += k
        if p.material_index == 1:
            scr += k
            sv.update(p.vertices)
        else:
            bv.update(p.vertices)
    low.evaluated_get(dg).to_mesh_clear()
    return tris - scr + len(EXPR_NAMES) * 3 * len(sv & bv)


def screen_bvh(ob):
    me = ob.data
    polys = [list(p.vertices) for p in me.polygons if p.material_index == 1]
    return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], polys)


def build_screen_layers(low, pc_ob, gw, gh):
    """Replace the (decimated) screen faces of low by 8 stacked layers, one per expression.
    Layer i shows atlas cell i (UV), rigid on 'head'. Basis: layer 0 full, others collapsed to a
    tiny patch 3 cm behind the glass. Shape key <EXPR>: layer 0 -> collapsed, layer i -> full."""
    bvh = screen_bvh(pc_ob)
    me = low.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    scr = [f for f in bm.faces if f.material_index == 1]
    # boundary loop between screen and bezel
    bedges = [e for e in bm.edges if any(f.material_index == 1 for f in e.link_faces)
              and any(f.material_index != 1 for f in e.link_faces)]
    adj = {}
    for e in bedges:
        a, b = e.verts
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    if any(len(v) != 2 for v in adj.values()):
        raise RuntimeError("screen boundary is not a simple loop")
    start = min(adj, key=lambda v: (v.co.z, v.co.x))
    loop, prev, cur = [start], None, start
    while True:
        nxt = adj[cur][0] if adj[cur][0] is not prev else adj[cur][1]
        if nxt is start:
            break
        loop.append(nxt)
        prev, cur = cur, nxt
    if len(loop) != len(adj):
        raise RuntimeError(f"screen boundary has several loops ({len(loop)} of {len(adj)})")
    L = [v.co.copy() for v in loop]
    bmesh.ops.delete(bm, geom=scr, context="FACES_ONLY")

    def on_glass(x, z, fallback_y):
        hit = bvh.ray_cast(V((x, -1.0, z)), V((0, 1, 0)), 2.0)
        return V((x, hit[0].y, z)) if hit[0] is not None else V((x, fallback_y, z))

    cx = sum(p.x for p in L) / len(L)
    cz = sum(p.z for p in L) / len(L)
    ymin = min(p.y for p in L)
    C = on_glass(cx, cz, ymin - 0.01)
    R = [on_glass(C.x + LAYER_RING * (p.x - C.x), C.z + LAYER_RING * (p.z - C.z),
                  C.y + LAYER_RING * (p.y - C.y)) for p in L]
    full = L + R + [C]
    hide_c = C + V((0, 0.03, 0))
    hidden = [hide_c + (p - C) * 0.002 for p in full]
    n = len(L)
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris += [(i, j, n + j), (i, n + j, n + i), (n + i, n + j, 2 * n)]
    # orient: front of the screen is -Y
    a, b, c = (full[k] for k in tris[0])
    if (b - a).cross(c - a).y > 0:
        tris = [(t[0], t[2], t[1]) for t in tris]

    dl = bm.verts.layers.deform.verify()
    uvl = bm.loops.layers.uv.active
    hg = low.vertex_groups["head"].index
    eps, band = 1.0 / 1024, (gh / gw) / 2

    def atlas_uv(p, cell):
        xd = p.x / B.S_HEAD
        zd = (p.z - B.HEAD_Z) / B.S_HEAD - B.ZC
        u, v = xd / gw + 0.5, zd / gh + 0.5
        u = eps + u * (0.25 - 2 * eps) + 0.25 * (cell % 4)
        v = 0.5 + 0.5 * (0.5 - band + v * 2 * band) - 0.5 * (cell // 4)
        return (0.5 + 0.5 * u, 0.5 + 0.5 * v)  # atlas -> top-right quarter of the shared texture

    layer_idx = []
    for cell in range(len(EXPR_NAMES)):
        vs = []
        for k, p in enumerate(full):
            v = bm.verts.new(p if cell == 0 else hidden[k])
            v[dl][hg] = 1.0
            vs.append(v)
        for t in tris:
            f = bm.faces.new([vs[k] for k in t])
            f.material_index = 0
            f.smooth = True
            for lp, k in zip(f.loops, t):
                lp[uvl].uv = atlas_uv(full[k], cell)
        layer_idx.append(vs)
    bm.verts.index_update()
    layer_idx = [[v.index for v in vs] for vs in layer_idx]
    bm.to_mesh(me)
    bm.free()
    while len(me.materials) > 1:
        me.materials.pop()
    low.shape_key_add(name="Basis", from_mix=False)
    for cell in range(1, len(EXPR_NAMES)):
        kb = low.shape_key_add(name=EXPR_NAMES[cell], from_mix=False)
        for k, vi in enumerate(layer_idx[0]):
            kb.data[vi].co = hidden[k]
        for k, vi in enumerate(layer_idx[cell]):
            kb.data[vi].co = full[k]
    for kb in me.shape_keys.key_blocks[1:]:
        kb.value = 0.0
    return {"boundary": n, "layer_tris": len(tris), "center": C}


def set_expression(ob, i):
    if ob.data.shape_keys is None:
        ob["expression"] = i
        ob.update_tag()
        return
    for kb in ob.data.shape_keys.key_blocks[1:]:
        kb.value = 1.0 if kb.name == EXPR_NAMES[i] else 0.0
    bpy.context.view_layer.update()


def quest_textures(low, src, atlas_path):
    """Bake body (left half of UV space) from the PC model, then fill the screen quarter.
    base 2048x1024 (sRGB), metal/rough 1024x512 (non-colour), emission 1024x512 (sRGB)."""
    me = low.data
    uvl = me.uv_layers.active.data
    for p in me.polygons:
        if p.material_index == 0:
            for li in p.loop_indices:
                u, v = uvl[li].uv
                uvl[li].uv = (0.5 * u, v)
    base = new_image("quest_base", 2048, height=1024)
    mr = new_image("quest_mr", 1024, noncolor=True, height=512)
    for img, mode in ((base, "color"), (mr, "mr")):
        tgt = body_only_copy(low, bake_material(f"bk_q_{mode}", "target", img))
        s = body_only_copy(src, bake_material(f"bk_qs_{mode}", mode))
        bake_emit(tgt, img, s, margin=max(4, img.size[0] // 256))
        for o in (tgt, s):
            bpy.data.objects.remove(o, do_unlink=True)

    def px(img):
        w, h = img.size
        a = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(a)
        return a.reshape(h, w, 4)

    def put(img, a):
        img.pixels.foreach_set(a.ravel())
        img.update()

    a = px(base)
    a[:, 1024:, :3] = GLASS_SRGB
    a[..., 3] = 1
    put(base, a)
    a = px(mr)
    a[:, 512:, 0], a[:, 512:, 1], a[:, 512:, 2] = 0.0, 0.12, 0.0  # glass: rough 0.12, metal 0
    a[..., 3] = 1
    put(mr, a)
    atl = bpy.data.images.load(atlas_path, check_existing=False)
    atl.scale(512, 256)
    emit = new_image("quest_emit", 1024, height=512)
    a = np.zeros((512, 1024, 4), np.float32)
    a[..., 3] = 1
    a[256:, 512:] = px(atl)
    put(emit, a)
    paths = (os.path.join(TEX, "quest_basecolor_2048x1024.png"), os.path.join(TEX, "quest_metalrough_1024x512.png"),
             os.path.join(TEX, "quest_emission_1024x512.png"))
    for img, pth in zip((base, mr, emit), paths):
        save_image(img, pth)
    mat = tex_body_material("NekiRobo_Quest", base, mr)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    t3 = nt.nodes.new("ShaderNodeTexImage")
    t3.image = emit
    nt.links.new(t3.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.0
    return mat, paths


def render_expressions(ob, sc, cam, head_c, tag):
    files = []
    for i, name in enumerate(EXPR_NAMES):
        set_expression(ob, i)
        f = os.path.join(RND, f"{tag}_expr_{i}_{name.lower()}.png")
        A.shoot(sc, cam, f, head_c, V((0, -3, 0)), True, scale=0.46, res=(450, 450))
        files.append(f)
    set_expression(ob, 0)
    stamp_grid(files, os.path.join(RND, f"{tag}_expressions_grid.png"), 4)
    return files


# =====================================================================
def write_stats(lines):
    with open(os.path.join(OUT, "rig_stats.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def tex_mem(sizes):
    return sum(w * h * 4 * 4 / 3 for w, h in sizes) / 2 ** 20  # RGBA8 + mipmaps, uncompressed


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    b = B.Builder()
    B.build_torso(b)
    right = B.build_right_side(b)
    right += B.build_stripes(b)
    B.mirror_dup(b, right)
    B.build_front_details(b)
    B.build_neck(b)
    gw, gh = B.build_head(b)
    ob, part, sect = B.to_object(b, gw, gh)
    ob.data.materials.append(B.body_material())
    atlas = A.build_atlas(gw * 1000, gh * 1000)
    ob.data.materials.append(B.glass_material(atlas))
    ob["expression"] = 0
    pc_tris = tri_count(ob, eval_=False)

    bl = skeleton()
    arm = make_armature(bl)
    used = compute_weights(ob, part, sect, bl)
    unused = [n for n, *_ in bl if n not in used]
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    ob.parent = arm

    # textures (PC): own UVs + bake from vertex colours
    smart_uv_body(ob, margin=0.002)
    base, mr = bake_textures(ob, "pc", 2048, 1024)
    ob.data.materials[0] = tex_body_material("NekiRobo_Body_Tex", base, mr)

    # renders (PC)
    sc, cam = B.setup_scene()
    render_eevee(sc)
    render_set(arm, [ob], sc, cam, "pc")
    render_poses(arm, sc, cam, "pc")

    # export PC
    vrm_pc = os.path.join(OUT, "nekirrobo_pc.vrm")
    info_pc = export_vrm(vrm_pc, ob, bl, os.path.join(TEX, "pc_basecolor_2048.png"),
                         os.path.join(TEX, "pc_metalrough_1024.png"), A.ATLAS_PATH, "PC")
    export_fbx(os.path.join(OUT, "nekirrobo_pc.fbx"), arm, ob)

    # Quest / Mobile
    low, removed = make_quest(ob, arm, gw, gh)
    smart_uv_body(low, margin=0.004)
    render_eevee_needed = True
    qmat, qpaths = quest_textures(low, ob, A.ATLAS_PATH)
    scr = build_screen_layers(low, ob, gw, gh)
    low.data.materials[0] = qmat
    q_tris = tri_count(low, eval_=False)
    q_mats = len(low.data.materials)
    vrm_q = os.path.join(OUT, "nekirrobo_quest.vrm")
    info_q = export_vrm_quest(vrm_q, low, bl, *qpaths)
    export_fbx(os.path.join(OUT, "nekirrobo_quest.fbx"), arm, low)
    keys_before = [kb.value for kb in low.data.shape_keys.key_blocks[1:]]
    set_expression(low, 0)
    print("quest shape key values after export (reset to 0):", keys_before)

    # renders (Quest): hide PC model
    if render_eevee_needed:
        render_eevee(sc)
    ob.hide_render = True
    low.hide_render = False
    render_set(arm, [low], sc, cam, "quest")
    apply_pose(arm, "wave")
    A.shoot(sc, cam, os.path.join(RND, "quest_pose_wave.png"), V((0, 0, 0.92)), V((2.6, -4.2, 0.4)), False,
            lens=60, res=(800, 1000))
    reset_pose(arm)
    head_c = V((0, -0.2, scr["center"].z - 0.03))
    render_expressions(low, sc, cam, head_c, "quest")
    A.shoot(sc, cam, os.path.join(RND, "quest_head_threequarter.png"), head_c, V((1.2, -1.6, 0.25)), False,
            lens=85, res=(700, 700))
    low.hide_render = True
    ob.hide_render = False
    render_expressions(ob, sc, cam, head_c, "pc")
    A.shoot(sc, cam, os.path.join(RND, "pc_head_threequarter.png"), head_c, V((1.2, -1.6, 0.25)), False,
            lens=85, res=(700, 700))
    stamp_grid([os.path.join(RND, "pc_expressions_grid.png"), os.path.join(RND, "quest_expressions_grid.png")],
               os.path.join(RND, "compare_pc_quest_expressions.png"), 1)
    stamp_grid([os.path.join(RND, "pc_head_threequarter.png"), os.path.join(RND, "quest_head_threequarter.png")],
               os.path.join(RND, "compare_pc_quest_head.png"), 2)
    ob.hide_render = False
    low.hide_render = True
    # side-by-side PC vs Quest (front, arms down)
    stamp_grid([os.path.join(RND, "pc_rest_front.png"), os.path.join(RND, "quest_rest_front.png")],
               os.path.join(RND, "compare_pc_quest_front.png"), 2)
    stamp_grid([os.path.join(RND, "pc_rest_threequarter.png"), os.path.join(RND, "quest_rest_threequarter.png")],
               os.path.join(RND, "compare_pc_quest_threequarter.png"), 2)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "nekirrobo_rig.blend"))
    mb = lambda p: os.path.getsize(p) / 2 ** 20  # noqa: E731
    write_stats([
        f"bones: {len(bl)} (humanoid incl. 30 finger bones + 2 toes; all mapped as VRM 1.0 humanBones)",
        f"bones without any weight: {unused or 'none'}",
        f"PC: triangles {pc_tris}, vrm {mb(vrm_pc):.2f} MB, gltf vertices {info_pc['vertices']}, materials 2",
        f"    textures: base 2048, metal/rough 1024, face atlas 1024x512 -> ~{tex_mem([(2048, 2048), (1024, 1024), (1024, 512)]):.0f} MB uncompressed",
        f"Quest: triangles {q_tris} (limit {QUEST_MAX}), small pieces removed {removed}, vrm {mb(vrm_q):.2f} MB, "
        f"gltf vertices {info_q['vertices']}, materials {q_mats}, meshes 1",
        f"    screen: {len(EXPR_NAMES)} layers x {scr['layer_tris']} tris (boundary {scr['boundary']}), expressions = shape keys",
        f"    textures: base 2048x1024, metal/rough 1024x512, emission 1024x512 -> ~{tex_mem([(2048, 1024), (1024, 512), (1024, 512)]):.0f} MB uncompressed",
        f"fbx: pc {mb(os.path.join(OUT, 'nekirrobo_pc.fbx')):.2f} MB, quest {mb(os.path.join(OUT, 'nekirrobo_quest.fbx')):.2f} MB",
        f"author: {AUTHOR}",
        "PC expressions (VRM custom, screen texture offset): " + ", ".join(
            f"{n}=({0.25 * (i % 4):.2f},{0.5 * (i // 4):.1f})" for i, n in enumerate(EXPR_NAMES)),
        f"blender: {bpy.app.version_string}",
    ])


if __name__ == "__main__":
    main()
