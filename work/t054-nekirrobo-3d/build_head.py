"""T054 nekirrobo head (CRT monitor) - procedural build for Blender 5.2 LTS.

Run (from workspace root, after scripts/setup-blender.ps1):
  tools\\blender\\blender.exe -b --factory-startup --python-exit-code 1 -P work\\t054-nekirrobo-3d\\build_head.py

Outputs (next to this file):
  nekirrobo_head.blend, renders/head_{front,side,back,threequarter}.png, head_stats.txt

Design rules (2026-12-14 reference, Morita-san):
  - beige CRT body, near-black teal screen.
  - face (rev.2, Morita-san 2026-12-14 "lines too thin, not painted"):
    two FILLED tall yellow ellipse eyes + a THICK filled smile arc, sized and
    placed from the controller reference (front bezel 423px = 0.42 m, ~1 px = 1 mm).
  - no cable behind the neck / on the back.
  - one material, colours in a colour attribute (later baked to one atlas).
  - budget for the head: ~1,200 tris (whole avatar <= 7,500).
Units: metres. Avatar height ~1.70 m. Front of the avatar faces -Y.
"""

import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_BLEND = os.path.join(HERE, "nekirrobo_head.blend")
OUT_DIR = os.path.join(HERE, "renders")
HEAD_BOTTOM_Z = 1.30  # bottom of the control strip = top of the neck

# ---- palette (sRGB, stored in a BYTE_COLOR attribute) ----
COL = {
    "beige": (0.80, 0.75, 0.63),
    "bezel_in": (0.55, 0.52, 0.45),
    "screen": (0.045, 0.085, 0.09),  # near-black dark teal (reference glass)
    "face": (1.00, 0.80, 0.08),
    "knob": (0.35, 0.33, 0.30),
    "button": (0.62, 0.58, 0.50),
    "vent": (0.15, 0.14, 0.13),
}
PART_IDS = {name: i for i, name in enumerate(COL)}
GLOW = {"face": 1.0}

# ---- dimensions ----
BEZ_W, BEZ_H, BEZ_D = 0.42, 0.34, 0.16  # front box
BEZ_Y0 = -BEZ_D / 2  # front surface y
STRIP_W, STRIP_H, STRIP_D = 0.40, 0.055, 0.15
REAR_LEN = 0.28  # tapered rear housing length


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.part = self.bm.faces.layers.int.new("part")

    def tag(self, faces, name):
        for f in faces:
            if f.is_valid:
                f[self.part] = PART_IDS[name]

    def new_faces_since(self, before):
        return [f for f in self.bm.faces if f not in before]

    def box(self, center, size, name, bevel=0.0, segs=1):
        before = set(self.bm.faces)
        mat = Matrix.Translation(center) @ Matrix.Diagonal((*size, 1.0))
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=mat)
        faces = self.new_faces_since(before)
        if bevel > 0:
            edges = list({e for f in faces for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, offset_type="OFFSET",
                            segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
            faces = self.new_faces_since(before)
        self.tag(faces, name)
        return faces

    def cylinder_y(self, center, radius, depth, name, segs=10):
        """Cylinder whose axis points along Y (sticks out of the front)."""
        before = set(self.bm.faces)
        mat = Matrix.Translation(center) @ Matrix.Rotation(math.radians(90), 4, "X")
        bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs,
                              radius1=radius, radius2=radius, depth=depth, matrix=mat)
        faces = self.new_faces_since(before)
        self.tag(faces, name)
        return faces

    def strip(self, pts_out, pts_in, y, name, closed):
        """Flat ribbon facing -Y from two point lists (x, z)."""
        bm = self.bm
        vo = [bm.verts.new((x, y, z)) for x, z in pts_out]
        vi = [bm.verts.new((x, y, z)) for x, z in pts_in]
        n = len(vo)
        faces = []
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            f = bm.faces.new((vo[i], vo[j], vi[j], vi[i]))
            f.normal_update()
            if f.normal.y > 0:
                f.normal_flip()
            faces.append(f)
        self.tag(faces, name)
        return faces

    def disc_y(self, cx, cz, a, bb, y, name, n=16):
        """Filled flat ellipse facing -Y (one n-gon -> n-2 triangles on export)."""
        vs = [self.bm.verts.new((cx + a * math.cos(t), y, cz + bb * math.sin(t)))
              for t in (2 * math.pi * i / n for i in range(n))]
        f = self.bm.faces.new(vs)
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
        self.tag([f], name)
        return [f]


def front_face(faces):
    cands = [f for f in faces if f.is_valid and f.normal.y < -0.99]
    return max(cands, key=lambda f: f.calc_area())


def build(b: Builder, with_face=True):
    """Build the head. with_face=False skips the geometry face (the avatar uses
    a textured screen plate instead). Returns (screen_face, screen_y, zc)."""
    bm = b.bm
    zc = HEAD_BOTTOM_Z + STRIP_H + BEZ_H / 2  # bezel centre height

    # 1) front bezel box, rounded edges
    bez = b.box(Vector((0, 0, zc)), (BEZ_W, BEZ_D, BEZ_H), "beige", bevel=0.014, segs=2)
    bm.normal_update()
    f = front_face(bez)
    # flat outer frame
    # (rev.2: frames slimmer so the glass is ~0.33 x 0.25 m like the reference)
    r = bmesh.ops.inset_individual(bm, faces=[f], thickness=0.022, depth=0.0)
    # sloped inner frame going into the case
    r = bmesh.ops.inset_individual(bm, faces=[f], thickness=0.012, depth=-0.018)
    b.tag(r["faces"], "bezel_in")
    # screen: slight convex bulge like a CRT tube
    r = bmesh.ops.inset_individual(bm, faces=[f], thickness=0.012, depth=0.006)
    b.tag(r["faces"] + [f], "screen")
    bm.normal_update()
    screen_y = min(v.co.y for v in f.verts)

    # 2) tapered rear housing (smooth back: NO cable, NO sticker)
    rear_c = Vector((0, BEZ_D / 2 + REAR_LEN / 2 - 0.01, zc))
    rear = b.box(rear_c, (BEZ_W * 0.90, REAR_LEN, BEZ_H * 0.88), "beige")
    for v in {v for fc in rear for v in fc.verts}:
        if v.co.y > rear_c.y:
            v.co.x *= 0.62
            v.co.z = zc + (v.co.z - zc) * 0.62 + 0.02
    edges = list({e for fc in rear for e in fc.edges})
    before = set(bm.faces)
    bmesh.ops.bevel(bm, geom=edges, offset=0.008, offset_type="OFFSET", segments=1,
                    profile=0.5, affect="EDGES", clamp_overlap=True)
    b.tag(b.new_faces_since(before), "beige")

    # 3) control strip under the screen
    sz = HEAD_BOTTOM_Z + STRIP_H / 2
    sy = BEZ_Y0 + 0.01 + STRIP_D / 2
    b.box(Vector((0, sy, sz)), (STRIP_W, STRIP_D, STRIP_H), "beige", bevel=0.006, segs=1)
    sfront = sy - STRIP_D / 2

    # vents (left), buttons (middle), knobs (right)
    for i in range(6):
        b.box(Vector((-0.17 + i * 0.012, sfront - 0.0008, sz)), (0.004, 0.002, 0.03), "vent")
    for x in (-0.03, 0.0, 0.03):
        b.box(Vector((x, sfront - 0.004, sz)), (0.022, 0.008, 0.009), "button")
    for x, rad in ((0.085, 0.011), (0.12, 0.011), (0.165, 0.016)):
        b.cylinder_y(Vector((x, sfront - 0.007, sz)), rad, 0.014, "knob")

    screen_bounds = ([v.co.x for v in f.verts], [v.co.z for v in f.verts])
    if not with_face:
        return screen_bounds, screen_y, zc

    # 4) face (rev.2): FILLED yellow shapes, measured from the controller reference
    #    (screen centre = origin, 1 px ~ 1 mm on the 423 px bezel)
    fy = screen_y - 0.002
    fz = zc

    # eyes: tall filled ellipses, 28 x 46 mm, centres x +-48 mm, 45 mm above centre
    for side in (-1, 1):
        b.disc_y(side * 0.048, fz + 0.045, 0.014, 0.023, fy, "face", n=16)

    # mouth: thick smile arc. chord 184 mm, ends 15 mm below centre, bottom 58 mm below
    #        -> radius 120 mm, arc centre 62 mm above, from -140 to -40 deg, stroke 15 mm
    rad, w_mouth, n = 0.120, 0.015, 14
    cz = fz + 0.062
    a0, a1 = math.radians(-140), math.radians(-40)
    angs = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    o = [((rad + w_mouth / 2) * math.cos(t), cz + (rad + w_mouth / 2) * math.sin(t)) for t in angs]
    i_ = [((rad - w_mouth / 2) * math.cos(t), cz + (rad - w_mouth / 2) * math.sin(t)) for t in angs]
    b.strip(o, i_, fy, "face", closed=False)
    # rounded ends so the stroke does not look cut off
    for t in (a0, a1):
        b.disc_y(rad * math.cos(t), cz + rad * math.sin(t), w_mouth / 2, w_mouth / 2, fy, "face", n=8)
    return screen_bounds, screen_y, zc


def to_object(b: Builder):
    bm = b.bm
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new("NekiRobo_Head")
    names = list(COL)
    part_of = [f[b.part] for f in bm.faces]
    bm.to_mesh(me)
    bm.free()

    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    glow = me.attributes.new("glow", "FLOAT", "FACE")
    for poly, pid in zip(me.polygons, part_of):
        name = names[pid]
        rgb = COL[name]
        glow.data[poly.index].value = GLOW.get(name, 0.0)
        for li in poly.loop_indices:
            ca.data[li].color_srgb = (*rgb, 1.0)
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find("Col")

    ob = bpy.data.objects.new("NekiRobo_Head", me)
    bpy.context.scene.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name="face_lines")
    face_verts = {v for poly, pid in zip(me.polygons, part_of) if names[pid] == "face" for v in poly.vertices}
    vg.add(sorted(face_verts), 1.0, "REPLACE")
    ob.data.materials.append(make_material())
    for poly in me.polygons:
        poly.use_smooth = False
    return ob


def make_material():
    mat = bpy.data.materials.new("NekiRobo_Mat")
    nt = mat.node_tree  # node tree is always on in 5.x (use_nodes is deprecated)
    bsdf = nt.nodes.get("Principled BSDF")
    col = nt.nodes.new("ShaderNodeVertexColor")
    col.layer_name = "Col"
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "glow"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.3  # rev.2: 3.0 clipped to lemon yellow
    nt.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(col.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(attr.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs[0], bsdf.inputs["Emission Strength"])
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def render_views(ob):
    sc = bpy.context.scene
    # rev.2: EEVEE so the face emission (glow) shows; Workbench made the yellow dull
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    sun_data = bpy.data.lights.new("Key", "SUN")
    sun_data.energy = 3.0
    sun = bpy.data.objects.new("Key", sun_data)
    sun.rotation_euler = (math.radians(55), 0, math.radians(-30))
    sc.collection.objects.link(sun)
    sc.render.resolution_x = 900
    sc.render.resolution_y = 900
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"  # AgX greys out the beige
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    sc.world.color = (0.85, 0.85, 0.85)
    bg = sc.world.node_tree.nodes.get("Background") if sc.world.node_tree else None
    if bg:
        bg.inputs["Color"].default_value = (0.7, 0.7, 0.7, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    target = Vector((0, 0.06, HEAD_BOTTOM_Z + 0.20))
    views = {
        "front": (Vector((0, -3, 0)), True),
        "side": (Vector((3, 0, 0)), True),
        "back": (Vector((0, 3, 0)), True),
        "threequarter": (Vector((1.3, -1.6, 0.6)), False),
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, (off, ortho) in views.items():
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = 0.75
        cam_data.lens = 85
        cam.location = target + off
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT_DIR, f"head_{name}.png")
        bpy.ops.render.render(write_still=True)
    return cam


def stats(ob):
    me = ob.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    size = [max(v[i] for v in bb) - min(v[i] for v in bb) for i in range(3)]
    lines = [
        f"object: {ob.name}",
        f"triangles: {tris}",
        f"vertices: {len(me.vertices)}",
        f"materials: {len(me.materials)}",
        f"size W x D x H (m): {size[0]:.3f} x {size[1]:.3f} x {size[2]:.3f}",
        f"blender: {bpy.app.version_string}",
    ]
    with open(os.path.join(HERE, "head_stats.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    clear_scene()
    b = Builder()
    build(b)
    ob = to_object(b)
    render_views(ob)
    stats(ob)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)


if __name__ == "__main__":
    main()
