"""T054 nekirrobo full avatar: CRT head + expression screen + jersey body.

Run (from workspace root):
  tools\\blender\\blender.exe -b --factory-startup --python-exit-code 1 -P work\\t054-nekirrobo-3d\\build_avatar.py

Outputs (next to this file):
  nekirrobo_avatar.blend, face_atlas.png, avatar_stats.txt,
  renders/avatar/{full_front,full_threequarter,upper_threequarter,head_front}.png
  renders/avatar/expr_<n>_<name>.png, renders/avatar/expressions_grid.png

Expression switching (face-plate swap):
  - the screen is ONE quad (2 tris) with its own material "NekiRobo_Face".
  - face_atlas.png = 4 x 2 cells (1024 x 512, cell 256 x 256), one face per cell.
  - object custom property "expression" (0-7) -> shader shifts the UV by
    (col * 0.25, -row * 0.5). In VRM 1.0 the same shift is a TextureTransformBind
    (offset) per expression; in Unity it is the material main-texture offset.
Units: metres, avatar ~1.70 m, T-pose (VRM rest pose), front faces -Y.
"""

import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_head as H  # noqa: E402

OUT_BLEND = os.path.join(HERE, "nekirrobo_avatar.blend")
OUT_DIR = os.path.join(HERE, "renders", "avatar")
ATLAS_PATH = os.path.join(HERE, "face_atlas.png")

# ---- extra palette for the body (sRGB) ----
H.COL.update({
    "jersey": (0.075, 0.075, 0.085),
    "white": (0.93, 0.93, 0.91),
    "zip": (0.50, 0.50, 0.52),
    "mech": (0.60, 0.62, 0.64),
    "joint": (0.22, 0.23, 0.25),
    "shoe": (0.55, 0.56, 0.58),
    "sole": (0.88, 0.87, 0.84),
})
H.PART_IDS.clear()
H.PART_IDS.update({n: i for i, n in enumerate(H.COL)})

EXPRESSIONS = ["normal", "bad", "ok", "fever", "fumble", "poison", "damage", "battle"]
EXPR_JA = ["ノーマル", "失敗BAD", "成功OK", "クリティカルFEVER", "ファンブル", "中毒", "ダメージ", "バトル"]


# =====================================================================
# body geometry
# =====================================================================
def tri_count(bm):
    return sum(len(f.verts) - 2 for f in bm.faces)


def tube(b, path, radii, name, segs=10, ref=(0, 0, 1), stripe=None, stripe_name="white",
         caps=(True, True)):
    """Lofted tube along `path` (list of Vector) with elliptical rings.
    radii[i] = (r_side, r_u). ref = reference direction used for the ring frame.
    stripe = (centre_angle, half_angle): faces between those angles get stripe_name."""
    bm = b.bm
    ref = Vector(ref)
    angs = [2 * math.pi * k / segs for k in range(segs)]
    stripe_pair = None
    if stripe:
        c, hw = stripe
        lo, hi = (c - hw) % (2 * math.pi), (c + hw) % (2 * math.pi)
        angs = [a for a in angs if min(abs(a - c), 2 * math.pi - abs(a - c)) > hw * 1.6]
        angs = sorted(angs + [lo, hi])
        stripe_pair = (angs.index(lo), angs.index(hi))
    n = len(angs)
    rings = []
    for i, p in enumerate(path):
        if i == 0:
            d = path[1] - path[0]
        elif i == len(path) - 1:
            d = path[-1] - path[-2]
        else:
            d = path[i + 1] - path[i - 1]
        d.normalize()
        side = ref.cross(d)
        side.normalize()
        u = d.cross(side)
        rs, ru = radii[i]
        rings.append([bm.verts.new(p + side * (rs * math.cos(a)) + u * (ru * math.sin(a))) for a in angs])
    body, stripe_faces = [], []
    for i in range(len(rings) - 1):
        axis_mid = (path[i] + path[i + 1]) / 2
        for k in range(n):
            k2 = (k + 1) % n
            f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - axis_mid) < 0:
                f.normal_flip()
            if stripe_pair and k == stripe_pair[0] and k2 == stripe_pair[1]:
                stripe_faces.append(f)
            else:
                body.append(f)
    for idx, flag in ((0, caps[0]), (-1, caps[1])):
        if not flag:
            continue
        f = bm.faces.new(rings[idx])
        f.normal_update()
        out = (path[0] - path[1]) if idx == 0 else (path[-1] - path[-2])
        if f.normal.dot(out) < 0:
            f.normal_flip()
        body.append(f)
    b.tag(body, name)
    if stripe_faces:
        b.tag(stripe_faces, stripe_name)


def build_body(b):
    V = Vector
    # torso (jersey jacket), rings bottom -> top; frame: rs = width (X), ru = depth (Y)
    torso_z = [0.88, 1.00, 1.12, 1.20, 1.25, 1.275]
    torso_r = [(0.175, 0.115), (0.165, 0.110), (0.185, 0.115), (0.200, 0.110), (0.150, 0.090), (0.085, 0.072)]
    tube(b, [V((0, 0, z)) for z in torso_z], torso_r, "jersey", segs=12, ref=(0, -1, 0),
         stripe=(math.pi / 2, 0.05), stripe_name="zip")
    # collar + mechanical neck up into the control strip of the head (z 1.30)
    tube(b, [V((0, 0, 1.24)), V((0, 0, 1.285))], [(0.088, 0.078)] * 2, "jersey", segs=10, ref=(0, -1, 0))
    tube(b, [V((0, 0.005, 1.26)), V((0, 0.005, 1.31))], [(0.042, 0.042)] * 2, "mech", segs=8, ref=(0, -1, 0))
    tube(b, [V((0, 0.005, 1.288)), V((0, 0.005, 1.298))], [(0.047, 0.047)] * 2, "joint", segs=8, ref=(0, -1, 0))

    for s in (1, -1):
        # sleeve (jersey) shoulder -> elbow, white line on top
        xs = [0.15, 0.30, 0.44, 0.46]
        rr = [(0.064, 0.066), (0.060, 0.060), (0.053, 0.052), (0.050, 0.049)]
        tube(b, [V((s * x, 0, 1.18)) for x in xs], rr, "jersey", segs=10, ref=(0, 0, 1),
             stripe=(math.pi / 2, 0.22))
        # elbow joint + mechanical forearm + piston + wrist
        tube(b, [V((s * 0.445, 0, 1.18)), V((s * 0.485, 0, 1.18))], [(0.044, 0.044)] * 2, "joint", segs=8)
        tube(b, [V((s * 0.48, 0, 1.18)), V((s * 0.66, 0, 1.18))], [(0.037, 0.035), (0.029, 0.027)], "mech", segs=8)
        b.box(V((s * 0.57, 0.0, 1.148)), (0.15, 0.012, 0.012), "joint")
        tube(b, [V((s * 0.655, 0, 1.18)), V((s * 0.68, 0, 1.18))], [(0.026, 0.026)] * 2, "joint", segs=8)
        # mechanical hand: palm, 4 two-part fingers with dark knuckles, thumb (forward, -Y)
        hand_before = set(b.bm.faces)
        b.box(V((s * 0.725, 0, 1.18)), (0.09, 0.085, 0.03), "mech", bevel=0.006, segs=1)
        for y, ln in ((-0.03, 0.036), (-0.01, 0.042), (0.01, 0.039), (0.03, 0.030)):
            x0 = 0.77
            b.box(V((s * (x0 + 0.004), y, 1.18)), (0.008, 0.019, 0.02), "joint")
            b.box(V((s * (x0 + 0.008 + ln / 2), y, 1.18)), (ln, 0.017, 0.018), "mech")
            x1 = x0 + 0.008 + ln
            b.box(V((s * (x1 + 0.003), y, 1.176)), (0.006, 0.016, 0.017), "joint")
            b.box(V((s * (x1 + 0.006 + 0.014), y, 1.172)), (0.028, 0.016, 0.016), "mech")
        b.box(V((s * 0.705, -0.052, 1.176)), (0.022, 0.016, 0.02), "joint")
        b.box(V((s * 0.712, -0.075, 1.174)), (0.02, 0.03, 0.018), "mech")
        # rev.1 render: hands read too small next to the forearm -> scale 1.25 about the wrist
        piv = V((s * 0.68, 0, 1.18))
        for v in {v for f in b.bm.faces if f not in hand_before for v in f.verts}:
            v.co = piv + (v.co - piv) * 1.25

    # pants: pelvis block + legs with white outer side line
    tube(b, [V((0, 0, 1.00)), V((0, 0, 0.90)), V((0, 0, 0.80))],
         [(0.163, 0.105), (0.168, 0.108), (0.155, 0.098)], "jersey", segs=12, ref=(0, -1, 0))
    for s in (1, -1):
        zs = [0.88, 0.50, 0.16, 0.09]
        rr = [(0.085, 0.088), (0.068, 0.070), (0.058, 0.060), (0.062, 0.064)]
        outer = 0.0 if s > 0 else math.pi
        tube(b, [V((s * 0.095, 0.0, z)) for z in zs], rr, "jersey", segs=10, ref=(0, -1, 0),
             stripe=(outer, 0.17))
        # sneakers: grey upper (lower at the toe) + off-white sole
        before = set(b.bm.faces)
        b.box(V((s * 0.095, -0.04, 0.052)), (0.10, 0.26, 0.07), "shoe", bevel=0.02, segs=2)
        for v in {v for f in b.bm.faces if f not in before for v in f.verts}:
            if v.co.y < -0.04:
                t = min(1.0, (-0.04 - v.co.y) / 0.13)
                v.co.z = 0.024 + (v.co.z - 0.024) * (1.0 - 0.4 * t)
        b.box(V((s * 0.095, -0.04, 0.013)), (0.108, 0.275, 0.026), "sole", bevel=0.008, segs=1)


# =====================================================================
# expression atlas (drawn with numpy; no external image tools needed)
# =====================================================================
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000", "G": "01110 10001 10000 10111 10001 10001 01111",
    "I": "01110 00100 00100 00100 00100 00100 01110", "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "0": "01110 10011 10101 11001 10001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}

C_SCREEN = np.array(H.COL["screen"])
C_YEL = np.array(H.COL["face"])


class Cell:
    """One 256 x 256 atlas cell, drawn in millimetres on the real screen size."""

    def __init__(self, px, w_mm, bg):
        self.s = px / w_mm  # px per mm
        idx = (np.arange(px) + 0.5 - px / 2) / self.s
        self.X, self.Z = np.meshgrid(idx, -idx)  # rows top->bottom, z up
        self.img = np.ones((px, px, 3)) * np.array(bg)

    def paint(self, d, col):
        cov = np.clip(0.5 - d * self.s, 0.0, 1.0)[..., None]
        self.img = self.img * (1 - cov) + np.array(col) * cov

    def ellipse_d(self, cx, cz, a, b_):
        k = np.sqrt(((self.X - cx) / a) ** 2 + ((self.Z - cz) / b_) ** 2)
        return (k - 1) * min(a, b_)

    def seg_d(self, p0, p1, w):
        px, pz = self.X - p0[0], self.Z - p0[1]
        vx, vz = p1[0] - p0[0], p1[1] - p0[1]
        t = np.clip((px * vx + pz * vz) / (vx * vx + vz * vz), 0, 1)
        return np.hypot(px - t * vx, pz - t * vz) - w / 2

    def poly(self, pts, w, col):
        d = np.minimum.reduce([self.seg_d(pts[i], pts[i + 1], w) for i in range(len(pts) - 1)])
        self.paint(d, col)

    def arc(self, cx, cz, r, a0, a1, w, col):
        ang = np.arctan2(self.Z - cz, self.X - cx)
        d_arc = np.abs(np.hypot(self.X - cx, self.Z - cz) - r)
        ends = [np.hypot(self.X - (cx + r * math.cos(a)), self.Z - (cz + r * math.sin(a))) for a in (a0, a1)]
        d = np.where((ang >= a0) & (ang <= a1), d_arc, np.minimum(*ends)) - w / 2
        self.paint(d, col)

    def text(self, s, p, col, cx=0.0, cz=0.0):
        cols = 6 * len(s) - 1
        left, top = cx - cols * p / 2, cz + 7 * p / 2
        for ci, ch in enumerate(s):
            for ri, row in enumerate(FONT[ch].split()):
                for k, bit in enumerate(row):
                    if bit == "1":
                        rx = left + (ci * 6 + k + 0.5) * p
                        rz = top - (ri + 0.5) * p
                        d = np.maximum(np.abs(self.X - rx) - p / 2, np.abs(self.Z - rz) - p / 2)
                        self.paint(d, col)


def smile(c, col):
    """Approved rev.2 face: filled tall eyes 28x46 mm at x +-48, z +45; 15 mm smile arc."""
    for sd in (-1, 1):
        c.paint(c.ellipse_d(sd * 48, 45, 14, 23), col)
    c.arc(0, 62, 120, math.radians(-140), math.radians(-40), 15, col)


def draw_cell(i, w_mm, h_mm, px=256):
    fit = lambda cols, want: min(want, 0.86 * w_mm / cols)  # noqa: E731
    if i == 0:  # normal
        c = Cell(px, w_mm, C_SCREEN)
        smile(c, C_YEL)
    elif i == 1:  # BAD
        c = Cell(px, w_mm, C_SCREEN)
        c.text("BAD", fit(17, 15), (0.95, 0.13, 0.10))
    elif i == 2:  # OK
        c = Cell(px, w_mm, C_SCREEN)
        c.text("OK", fit(11, 18), (0.20, 0.95, 0.30))
    elif i == 3:  # FEVER (critical)
        c = Cell(px, w_mm, (1.0, 0.84, 0.10))
        c.text("FEVER", fit(29, 10), (0.02, 0.55, 0.15))
    elif i == 4:  # fumble: blue screen with white text lines
        c = Cell(px, w_mm, (0.05, 0.27, 0.80))
        x0 = -0.40 * w_mm
        for k, ln in enumerate((0.55, 0.42, 0.68, 0.30, 0.60, 0.22, 0.48)):
            z = 0.33 * h_mm - k * 0.11 * h_mm
            c.poly([(x0, z), (x0 + ln * w_mm, z)], 8, (0.95, 0.95, 0.95))
    elif i == 5:  # poison: green face + drool from the mouth corner
        c = Cell(px, w_mm, C_SCREEN)
        g = (0.35, 0.95, 0.20)
        smile(c, g)
        ex, ez = 120 * math.cos(math.radians(-40)), 62 + 120 * math.sin(math.radians(-40))
        c.poly([(ex, ez), (ex + 2, ez - 30)], 11, g)
        c.paint(c.ellipse_d(ex + 2, ez - 44, 8, 11), g)
    elif i == 6:  # damage: blue screen with white cracks
        c = Cell(px, w_mm, (0.07, 0.30, 0.82))
        wc = (0.97, 0.97, 0.97)
        o = (30, 20)
        for br in ([o, (70, 60), (95, 68), (140, 110)], [o, (-10, 50), (-40, 44), (-85, 95)],
                   [o, (20, -20), (42, -62), (30, -115)], [o, (-30, -5), (-72, -30), (-160, -18)],
                   [o, (90, 2), (160, -32)], [(70, 60), (58, 98)], [(-40, 44), (-58, 8)],
                   [(42, -62), (85, -84)], [(-72, -30), (-90, -75)]):
            c.poly(br, 4.5, wc)
    else:  # battle: red screen, yellow angry eyes, "he" mouth
        c = Cell(px, w_mm, (0.80, 0.08, 0.06))
        for sd in (-1, 1):
            cx, cz = sd * 50, 40
            de = c.ellipse_d(cx, cz, 16, 22)
            # cut the top with a line sloping down toward the centre
            slope = -0.65 * sd
            dh = (c.Z - (cz + 6 + slope * (c.X - cx))) / math.sqrt(1 + slope * slope)
            c.paint(np.maximum(de, dh), C_YEL)
        c.poly([(-60, -58), (0, -28), (60, -58)], 15, C_YEL)
    return c.img


def build_atlas(w_mm, h_mm):
    px = 256
    atlas = np.zeros((2 * px, 4 * px, 4))
    atlas[..., 3] = 1.0
    for i in range(8):
        r, cidx = divmod(i, 4)
        atlas[r * px:(r + 1) * px, cidx * px:(cidx + 1) * px, :3] = draw_cell(i, w_mm, h_mm, px)
    img = bpy.data.images.new("NekiRobo_FaceAtlas", 4 * px, 2 * px, alpha=False)
    img.pixels.foreach_set(np.flipud(atlas).astype(np.float32).ravel())  # Blender is bottom-up
    img.filepath_raw = ATLAS_PATH
    img.file_format = "PNG"
    img.save()
    img.pack()
    return img


def make_face_material(img):
    mat = bpy.data.materials.new("NekiRobo_Face")
    nt = mat.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_type = "OBJECT"
    attr.attribute_name = "expression"
    col = nt.nodes.new("ShaderNodeMath")
    col.operation = "FLOORED_MODULO"
    col.inputs[1].default_value = 4.0
    row = nt.nodes.new("ShaderNodeMath")
    row.operation = "DIVIDE"
    row.inputs[1].default_value = 4.0
    rowf = nt.nodes.new("ShaderNodeMath")
    rowf.operation = "FLOOR"
    ox = nt.nodes.new("ShaderNodeMath")
    ox.operation = "MULTIPLY"
    ox.inputs[1].default_value = 0.25
    oy = nt.nodes.new("ShaderNodeMath")
    oy.operation = "MULTIPLY"
    oy.inputs[1].default_value = -0.5
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    mp = nt.nodes.new("ShaderNodeMapping")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    L = nt.links.new
    L(attr.outputs["Fac"], col.inputs[0])
    L(attr.outputs["Fac"], row.inputs[0])
    L(row.outputs[0], rowf.inputs[0])
    L(col.outputs[0], ox.inputs[0])
    L(rowf.outputs[0], oy.inputs[0])
    L(ox.outputs[0], comb.inputs["X"])
    L(oy.outputs[0], comb.inputs["Y"])
    L(uv.outputs["UV"], mp.inputs["Vector"])
    L(comb.outputs[0], mp.inputs["Location"])
    L(mp.outputs[0], tex.inputs["Vector"])
    L(tex.outputs["Color"], em.inputs["Color"])
    L(em.outputs[0], out.inputs["Surface"])
    return mat


# =====================================================================
# assemble
# =====================================================================
def main():
    H.clear_scene()
    b = H.Builder()
    (xs, zs), screen_y, zc = H.build(b, with_face=False)
    head_tris = tri_count(b.bm)
    build_body(b)
    body_tris = tri_count(b.bm) - head_tris

    # screen plate: one quad 2 mm in front of the glass, a bit larger than the flat glass
    m = 0.008
    x0, x1, z0, z1 = min(xs) - m, max(xs) + m, min(zs) - m, max(zs) + m
    y = screen_y - 0.002
    vq = [b.bm.verts.new(c) for c in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]
    quad = b.bm.faces.new(vq)
    quad.normal_update()
    if quad.normal.y > 0:
        quad.normal_flip()
    b.tag([quad], "screen")
    w_mm, h_mm = (x1 - x0) * 1000, (z1 - z0) * 1000

    # UVs: quad -> centre band of cell 0 (top-left of the atlas)
    uvl = b.bm.loops.layers.uv.new("UVMap")
    eps = 0.5 / 1024
    band = (h_mm / w_mm) / 2
    for f in b.bm.faces:
        for lp in f.loops:
            lp[uvl].uv = (0.0, 0.0)
    for lp in quad.loops:
        u = (lp.vert.co.x - x0) / (x1 - x0)
        v = (lp.vert.co.z - z0) / (z1 - z0)
        lp[uvl].uv = (eps + u * (0.25 - 2 * eps), 0.5 + 0.5 * (0.5 - band + v * 2 * band))
    quad_index = None  # resolved after to_mesh
    quad_centre = Vector(((x0 + x1) / 2, y, (z0 + z1) / 2))

    ob = H.to_object(b)
    ob.name = ob.data.name = "NekiRobo"
    img = build_atlas(w_mm, h_mm)
    ob.data.materials.append(make_face_material(img))
    for p in ob.data.polygons:
        if len(p.vertices) == 4 and (p.center - quad_centre).length < 1e-4:
            p.material_index = 1
            quad_index = p.index
    assert quad_index is not None, "screen quad not found"
    ob["expression"] = 0
    ob.vertex_groups.remove(ob.vertex_groups["face_lines"])

    render_all(ob, zc)
    write_stats(ob, head_tris, body_tris, w_mm, h_mm)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)


def setup_scene():
    sc = bpy.context.scene
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    sun_data = bpy.data.lights.new("Key", "SUN")
    sun_data.energy = 3.0
    sun = bpy.data.objects.new("Key", sun_data)
    sun.rotation_euler = (math.radians(55), 0, math.radians(-30))
    sc.collection.objects.link(sun)
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    bg = sc.world.node_tree.nodes.get("Background") if sc.world.node_tree else None
    if bg:
        bg.inputs["Color"].default_value = (0.7, 0.7, 0.7, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def shoot(sc, cam, path, target, off, ortho, scale=1.0, lens=85, res=(900, 900)):
    cam.data.type = "ORTHO" if ortho else "PERSP"
    cam.data.ortho_scale = scale
    cam.data.lens = lens
    cam.location = target + off
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_all(ob, zc):
    sc, cam = setup_scene()
    os.makedirs(OUT_DIR, exist_ok=True)
    P = lambda n: os.path.join(OUT_DIR, n)  # noqa: E731
    body_c = Vector((0, 0.05, 0.86))
    head_c = Vector((0, 0.06, zc))
    shoot(sc, cam, P("full_front.png"), body_c, Vector((0, -5, 0)), True, scale=1.95, res=(1000, 1000))
    shoot(sc, cam, P("full_threequarter.png"), body_c, Vector((2.9, -3.8, 0.5)), False, lens=60, res=(900, 1100))
    shoot(sc, cam, P("upper_threequarter.png"), Vector((0, 0.05, 1.25)), Vector((1.4, -1.8, 0.95)), False,
          lens=50, res=(1000, 1000))
    shoot(sc, cam, P("head_front.png"), head_c, Vector((0, -3, 0)), True, scale=0.62)

    files = []
    for i, name in enumerate(EXPRESSIONS):
        ob["expression"] = i
        ob.update_tag()
        f = P(f"expr_{i}_{name}.png")
        shoot(sc, cam, f, head_c, Vector((0, -3, 0)), True, scale=0.62, res=(450, 450))
        files.append(f)
    ob["expression"] = 0
    make_grid(files, P("expressions_grid.png"))


def make_grid(files, out):
    cw, ch, lab = 450, 450, 44
    grid = np.ones((2 * (ch + lab), 4 * cw, 4))
    for i, f in enumerate(files):
        im = bpy.data.images.load(f)
        a = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        a = np.flipud(a.reshape(im.size[1], im.size[0], 4))
        r, c = divmod(i, 4)
        y0 = r * (ch + lab)
        grid[y0:y0 + ch, c * cw:(c + 1) * cw] = a
        label = f"{i} {EXPRESSIONS[i].upper()}"
        p = 4
        x = c * cw + (cw - (6 * len(label) - 1) * p) // 2
        yy = y0 + ch + (lab - 7 * p) // 2
        for ci, chh in enumerate(label):
            for ri, row in enumerate(FONT[chh].split()):
                for k, bit in enumerate(row):
                    if bit == "1":
                        xx = x + (ci * 6 + k) * p
                        grid[yy + ri * p:yy + (ri + 1) * p, xx:xx + p, :3] = 0.1
        bpy.data.images.remove(im)
    img = bpy.data.images.new("grid", grid.shape[1], grid.shape[0], alpha=False)
    img.pixels.foreach_set(np.flipud(grid).astype(np.float32).ravel())
    img.filepath_raw = out
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def write_stats(ob, head_tris, body_tris, w_mm, h_mm):
    me = ob.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    size = [max(v[i] for v in bb) - min(v[i] for v in bb) for i in range(3)]
    lines = [
        f"object: {ob.name}",
        f"triangles total: {tris}  (budget 7500)",
        f"  head (no face geometry): {head_tris}",
        f"  body (neck, jersey, mech arms/hands, sneakers): {body_tris}",
        "  screen plate: 2",
        f"vertices: {len(me.vertices)}",
        f"materials: {len(me.materials)} ({', '.join(m.name for m in me.materials)})",
        f"face atlas: face_atlas.png 1024x512, 4x2 cells, screen plate {w_mm:.0f} x {h_mm:.0f} mm",
        "expressions: " + ", ".join(f"{i}={n}" for i, n in enumerate(EXPRESSIONS)),
        f"size W x D x H (m): {size[0]:.3f} x {size[1]:.3f} x {size[2]:.3f}",
        f"blender: {bpy.app.version_string}",
    ]
    with open(os.path.join(HERE, "avatar_stats.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
