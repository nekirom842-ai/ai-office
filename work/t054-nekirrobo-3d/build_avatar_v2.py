"""T054 nekirrobo full avatar rev.3 (v2 script): detailed PC main model.

Morita-san 2026-12-15: "the shapes can be much finer". PC main model first
(~30k tris allowed, textures main 2048 / small 1024). Quest version = later decimation.

Run (from workspace root):
  tools\\blender\\blender.exe -b --factory-startup --python-exit-code 1 -P work\\t054-nekirrobo-3d\\build_avatar_v2.py

Outputs (next to this file, v1 files are NOT touched):
  nekirrobo_avatar_v2.blend, face_atlas_v2.png, avatar_v2_stats.txt, renders/avatar_v2/*.png

Proportions measured from the 4-view sheet (BA89...jpg) scaled to 1.70 m:
  head ~0.34 m wide (CRT scaled 0.8), short neck, jacket hem ~0.83 m, jogger cuffs,
  chunky sneakers ~0.29 m long. Design rules unchanged: beige CRT, no cable at the back,
  approved face (atlas, 8 expressions), black jersey with white double side lines,
  mechanical forearms/hands, grey sneakers. T-pose (VRM rest), front = -Y, metres.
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
import build_avatar as A  # noqa: E402  (face atlas drawing + expression shader)

OUT_BLEND = os.path.join(HERE, "nekirrobo_avatar_v2.blend")
OUT_DIR = os.path.join(HERE, "renders", "avatar_v2")
A.ATLAS_PATH = os.path.join(HERE, "face_atlas_v2.png")
V = Vector

COL = {
    "beige": (0.80, 0.75, 0.63), "beige_dark": (0.68, 0.63, 0.52), "bezel_in": (0.55, 0.52, 0.45),
    "glass": (0.045, 0.085, 0.09), "vent": (0.10, 0.095, 0.09), "button": (0.68, 0.64, 0.55),
    "knob": (0.28, 0.27, 0.26),
    "jersey": (0.07, 0.07, 0.08), "jersey_in": (0.03, 0.03, 0.035), "rib": (0.10, 0.10, 0.11),
    "white": (0.93, 0.93, 0.91), "zip": (0.55, 0.55, 0.57),
    "mech": (0.72, 0.70, 0.66), "mech_light": (0.84, 0.82, 0.77), "joint": (0.19, 0.20, 0.22),
    "copper": (0.75, 0.45, 0.22), "cable_red": (0.55, 0.12, 0.10),
    "shoe": (0.64, 0.65, 0.68), "shoe_light": (0.87, 0.87, 0.86), "shoe_accent": (0.42, 0.44, 0.50),
    "sole": (0.91, 0.90, 0.87), "sole_dark": (0.33, 0.33, 0.35), "lace": (0.95, 0.95, 0.94),
}
NAMES = list(COL)
PID = {n: i for i, n in enumerate(NAMES)}
METAL = {"mech": 0.75, "mech_light": 0.8, "joint": 0.6, "zip": 0.7, "copper": 0.9}
SECTIONS = ["head", "neck", "jacket", "sleeves", "forearms", "hands", "pants", "shoes", "stripes"]

# head (designed at real CRT size, then scaled)
W0, H0, STRIP_H = 0.42, 0.34, 0.055
ZC = STRIP_H + H0 / 2
GLASS_D, YG, BULGE = 0.045, -0.040, 0.018
S_HEAD, HEAD_Z, HEAD_Y = 0.80, 1.384, -0.045
AZ = 1.235  # arm axis height (T-pose)
EXPRESSIONS = A.EXPRESSIONS


def lerp(a, b, t):
    return a + (b - a) * t


# =====================================================================
# low-level builders
# =====================================================================
class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.part = self.bm.faces.layers.int.new("part")
        self.sect = self.bm.faces.layers.int.new("sect")
        self.section = "head"
        self.orient = []  # (face, outward hint) for single-sided decals

    def tag(self, faces, name):
        for f in faces:
            f[self.part] = PID[name]
            f[self.sect] = SECTIONS.index(self.section)
        return faces


def loft(b, rings, names, closed=True, cap0=False, cap1=False):
    """Skin a list of rings (same length, or a single point = fan).
    names: str, list per band, or callable(band_i, k)."""
    bm = b.bm
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    n = max(len(r) for r in rings)
    out = []
    for i in range(len(vr) - 1):
        a, c = vr[i], vr[i + 1]
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            if len(a) == 1:
                f = bm.faces.new((a[0], c[k], c[k2]))
            elif len(c) == 1:
                f = bm.faces.new((a[k], a[k2], c[0]))
            else:
                f = bm.faces.new((a[k], a[k2], c[k2], c[k]))
            nm = names(i, k) if callable(names) else (names if isinstance(names, str) else names[i])
            b.tag([f], nm)
            out.append(f)
    for flag, ring, idx in ((cap0, vr[0], 0), (cap1, vr[-1], -1)):
        if flag and len(ring) > 2:
            f = bm.faces.new(ring)
            nm = names(0 if idx == 0 else len(vr) - 2, 0) if callable(names) else (
                names if isinstance(names, str) else names[idx])
            b.tag([f], nm)
            out.append(f)
    return out


def frames(path, ref):
    out = []
    for i in range(len(path)):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = V(ref).cross(d)
        if side.length < 1e-6:
            side = V((1, 0, 0)).cross(d)
        side.normalize()
        out.append((side, d.cross(side)))
    return out


def pipe(b, path, radii, names, segs=16, ref=(0, 0, 1), caps=(True, True), ribs=None):
    """Tube along path. radii[i] = r or (r_side, r_up). ribs[i] = rib amplitude (fraction)."""
    path = [V(p) for p in path]
    rings = []
    for i, (p, (sd, u)) in enumerate(zip(path, frames(path, ref))):
        r = radii[i]
        rs, ru = r if isinstance(r, tuple) else (r, r)
        rib = ribs[i] if ribs else 0.0
        if rs <= 1e-6:
            rings.append([p.copy()])
            continue
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            m = 1 + rib * (k % 2)
            ring.append(p + sd * (rs * m * math.cos(a)) + u * (ru * m * math.sin(a)))
        rings.append(ring)
    return loft(b, rings, names, True, caps[0] and len(rings[0]) > 1, caps[1] and len(rings[-1]) > 1)


def cyl(b, c, axis, r, length, name, segs=16):
    axis = V(axis).normalized()
    ref = (0, 0, 1) if abs(axis.z) < 0.9 else (0, -1, 0)
    return pipe(b, [c - axis * (length / 2), c + axis * (length / 2)], [r, r], name, segs=segs, ref=ref)


def frame(d, up=(0, 0, 1)):
    x = V(d).normalized()
    y = V(up).cross(x)
    if y.length < 1e-6:
        y = V((0, 1, 0)).cross(x)
    y.normalize()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed()


def obox(b, c, size, name, R=None, bevel=0.0, segs=1):
    R = R if R is not None else Matrix.Identity(3)
    mat = Matrix.Translation(V(c)) @ R.to_4x4() @ Matrix.Diagonal((*size, 1.0))
    before = set(b.bm.faces)
    bmesh.ops.create_cube(b.bm, size=1.0, matrix=mat)
    faces = [f for f in b.bm.faces if f not in before]
    if bevel > 0:
        edges = list({e for f in faces for e in f.edges})
        bmesh.ops.bevel(b.bm, geom=edges, offset=bevel, offset_type="OFFSET", segments=segs,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
        faces = [f for f in b.bm.faces if f not in before]
    return b.tag(faces, name)


def decal(b, pts, name, hint):
    f = b.bm.faces.new([b.bm.verts.new(V(p)) for p in pts])
    b.tag([f], name)
    b.orient.append((f, V(hint)))
    return [f]


def bvh_of(b):
    b.bm.normal_update()
    return BVHTree.FromBMesh(b.bm)


def ribbon(b, bvh, rays, w, th, name, off=0.0006):
    """Flat raised strip laid on the surface found by ray casts (stripes, zips, laces)."""
    hits = []
    for o, d in rays:
        loc, nrm, _, _ = bvh.ray_cast(V(o), V(d))
        if loc is None:
            continue
        if nrm.dot(V(d)) > 0:
            nrm = -nrm
        hits.append((loc, nrm))
    rings = []
    for i, (p, n) in enumerate(hits):
        t = (hits[min(i + 1, len(hits) - 1)][0] - hits[max(i - 1, 0)][0]).normalized()
        sd = t.cross(n).normalized()
        n2 = sd.cross(t)
        if n2.dot(n) < 0:
            n2 = -n2
        q = p + n2 * off
        rings.append([q - sd * w / 2, q + sd * w / 2, q + sd * w / 2 + n2 * th, q - sd * w / 2 + n2 * th])
    if len(rings) < 2:
        return []
    return loft(b, rings, name, True, True, True)


def superellipse(c, z, rx, yf, yb, n=2.4, segs=40, rib=0.0, scale=1.0):
    pts = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        ca, sa = math.cos(a), math.sin(a)
        m = scale * (1 + rib * (k % 2))
        x = rx * math.copysign(abs(ca) ** (2 / n), ca)
        ry = yb if sa > 0 else yf
        y = ry * math.copysign(abs(sa) ** (2 / n), sa)
        pts.append(V((c[0] + x * m, c[1] + y * m, z)))
    return pts


def rrect(w, h, r, nc=6, ne=8):
    r = max(1e-4, min(r, w / 2 - 1e-4, h / 2 - 1e-4))
    hw, hh = w / 2 - r, h / 2 - r
    corners = [(hw, hh, 0), (-hw, hh, 90), (-hw, -hh, 180), (hw, -hh, 270)]
    pts = []
    for i, (cx, cz, a0) in enumerate(corners):
        for k in range(nc + 1):
            a = math.radians(a0 + 90 * k / nc)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        nx, nz, na = corners[(i + 1) % 4]
        p1 = (nx + r * math.cos(math.radians(na)), nz + r * math.sin(math.radians(na)))
        p0 = pts[-1]
        for k in range(1, ne + 1):
            t = k / (ne + 1)
            pts.append((lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t)))
    return pts


def rr3(w, h, r, y, zc):
    return [V((x, y, zc + z)) for x, z in rrect(w, h, r)]


# =====================================================================
# head: one closed loft glass -> bezel -> housing -> back panel
# =====================================================================
def corner_r(d):
    return 0.035 - 0.15 * d


def housing(t):
    """front tier t in [0,1]: y, w, h, r, zc (top almost level, bottom tapers up)."""
    w, h = lerp(0.386, 0.30, t), lerp(0.306, 0.24, t)
    return lerp(0.040, 0.300, t), w, h, lerp(0.03, 0.045, t), ZC + (0.306 - h) / 2 * 0.7


def build_head(b):
    b.section = "head"
    before = set(b.bm.verts)
    rings, names = [], []
    gw, gh = W0 - 2 * GLASS_D, H0 - 2 * GLASS_D
    ss = [0.0, 0.18, 0.36, 0.52, 0.66, 0.78, 0.88, 0.95, 1.0]
    for s in ss:
        y = YG - BULGE * (1 - s * s)
        rings.append([V((0, y, ZC))] if s == 0 else rr3(gw * s, gh * s, corner_r(GLASS_D) * s, y, ZC))
    names += ["glass"] * (len(ss) - 1)
    prof = [(0.029, -0.061, "bezel_in"), (0.027, -0.063, "bezel_in"), (0.024, -0.063, "beige_dark"),
            (0.022, -0.066, "beige_dark"), (0.016, -0.066, "beige")]
    for t in (30, 60, 90):  # rounded front edge
        prof.append((0.016 - 0.016 * math.sin(math.radians(t)), -0.050 - 0.016 * math.cos(math.radians(t)),
                     "beige"))
    prof += [(0.0, 0.030, "beige"), (0.004, 0.034, "beige"), (0.017, 0.034, "beige_dark")]
    for d, y, nm in prof:
        rings.append(rr3(W0 - 2 * d, H0 - 2 * d, corner_r(d), y, ZC))
        names.append(nm)
    # housing: front tier, step, rear tier, rounded back edge, recessed back panel
    for t, nm in ((0.0, "beige_dark"), (0.5, "beige")):
        y, w, h, r, zc = housing(t)
        rings.append(rr3(w, h, r, y, zc))
        names.append(nm)
    y5, w5, h5, r5, zc5 = housing(0.5)
    rings.append(rr3(w5 - 0.02, h5 - 0.02, r5, y5 + 0.006, zc5 + 0.008))
    names.append("beige")
    y1, w1, h1, r1, zc1 = housing(1.0)
    rings.append(rr3(w1, h1, r1, y1, zc1))
    names.append("beige")
    for dw, y, nm in ((0.012, 0.311, "beige"), (0.03, 0.315, "beige"), (0.09, 0.315, "beige_dark"),
                      (0.09, 0.309, "beige_dark")):
        rings.append(rr3(w1 - dw, h1 - dw * 0.9, max(0.01, r1 - dw / 2), y, zc1))
        names.append(nm)
    rings.append([V((0, 0.309, zc1))])
    names.append("beige_dark")
    loft(b, rings, names)

    # side vents on the rear tier, top vents near the back (dark slits, no cable anywhere)
    yA, wA, hA, rA, zcA = y5 + 0.006, w5 - 0.02, h5 - 0.02, r5, zc5 + 0.008

    def rear(y):
        t = (y - yA) / (y1 - yA)
        return lerp(wA, w1, t), lerp(hA, h1, t), lerp(zcA, zc1, t)

    for side in (1, -1):
        for ya, yb_ in ((0.19, 0.235), (0.245, 0.29)):
            for zr in np.linspace(-0.055, 0.065, 9):
                pts = []
                for y, dz in ((ya, -0.0028), (yb_, -0.0028), (yb_, 0.0028), (ya, 0.0028)):
                    w, h, zc = rear(y)
                    pts.append((side * (w / 2 + 0.0007), y, zc + zr * h / hA + dz))
                decal(b, pts, "vent", (side, 0, 0))
    for y in np.linspace(0.205, 0.285, 6):
        w, h, zc = rear(y)
        zt = zc + h / 2 + 0.0007
        decal(b, [(-0.09, y - 0.003, zt), (0.09, y - 0.003, zt), (0.09, y + 0.003, zt), (-0.09, y + 0.003, zt)],
              "vent", (0, 0, 1))

    # control strip under the screen
    zs = STRIP_H / 2
    obox(b, (0, 0.005, zs + 0.0005), (0.40, 0.13, 0.054), "beige", bevel=0.007, segs=3)
    fy = 0.005 - 0.065
    for x in np.linspace(-0.180, -0.120, 9):
        decal(b, [(x - 0.0017, fy - 0.0007, zs - 0.015), (x + 0.0017, fy - 0.0007, zs - 0.015),
                  (x + 0.0017, fy - 0.0007, zs + 0.015), (x - 0.0017, fy - 0.0007, zs + 0.015)], "vent", (0, -1, 0))
    for x in (-0.05, -0.022, 0.006):
        obox(b, (x, fy - 0.003, zs), (0.022, 0.007, 0.010), "button", bevel=0.0022, segs=2)
    for x, r in ((0.062, 0.010), (0.092, 0.010), (0.150, 0.017)):
        pipe(b, [(x, fy + 0.002, zs), (x, fy - 0.010, zs), (x, fy - 0.0125, zs)], [r, r, r * 0.82], "knob",
             segs=20, ref=(0, 0, 1))
        obox(b, (x, fy - 0.0128, zs + r * 0.45), (0.0022, 0.0012, r * 0.65), "mech_light")
    decal(b, [(0.115, fy - 0.0007, zs + 0.004), (0.121, fy - 0.0007, zs + 0.004), (0.121, fy - 0.0007, zs + 0.010),
              (0.115, fy - 0.0007, zs + 0.010)], "copper", (0, -1, 0))  # small power lamp

    for v in set(b.bm.verts) - before:
        v.co = V((v.co.x * S_HEAD, v.co.y * S_HEAD + HEAD_Y, v.co.z * S_HEAD + HEAD_Z))
    return gw, gh


# =====================================================================
# body
# =====================================================================
TORSO = [  # z, half width, front depth, back depth
    (0.875, .168, .108, .102), (0.95, .166, .110, .104), (1.04, .172, .116, .108), (1.12, .182, .121, .113),
    (1.19, .188, .119, .114), (1.235, .184, .112, .110), (1.270, .166, .098, .100), (1.298, .132, .082, .088),
    (1.318, .085, .068, .074)]


def build_torso(b):
    b.section = "jacket"
    rings = [superellipse((0, 0), z, rx, yf, yb) for z, rx, yf, yb in TORSO]
    loft(b, rings, "jersey", cap0=True, cap1=True)
    z0, rx, yf, yb = TORSO[0]
    hem = [superellipse((0, 0), 0.832, rx, yf, yb, scale=0.93),
           superellipse((0, 0), 0.834, rx, yf, yb, scale=1.008, rib=0.018),
           superellipse((0, 0), 0.884, rx, yf, yb, scale=1.008, rib=0.018),
           superellipse((0, 0), 0.894, rx, yf, yb, scale=0.985)]
    loft(b, hem, ["jersey_in", "rib", "rib"], cap0=True)
    # pants waist / pelvis (under the jacket)
    b.section = "pants"
    pel = [(0.96, .158, .098, .098), (0.88, .162, .100, .100), (0.80, .160, .092, .100), (0.76, .140, .080, .088),
           (0.735, .09, .06, .06)]
    loft(b, [superellipse((0, 0), z, rx, yf, yb, n=2.2) for z, rx, yf, yb in pel], "jersey", cap0=True, cap1=True)
    for s in (1, -1):  # drawstrings hanging under the hem
        pipe(b, [(s * 0.016, -0.112, 0.845), (s * 0.019, -0.114, 0.80), (s * 0.023, -0.113, 0.765)],
             [0.0032] * 3, "rib", segs=8, ref=(1, 0, 0))
        pipe(b, [(s * 0.023, -0.113, 0.768), (s * 0.024, -0.113, 0.748)], [0.0042, 0.0038], "zip", segs=8,
             ref=(1, 0, 0))


def build_right_side(b):
    """Right arm (+X) and right leg; mirrored afterwards."""
    start = set(b.bm.faces)
    # ---- sleeve with rounded shoulder cap ----
    b.section = "sleeves"
    path, radii = [], []
    for x in (0.126, 0.132, 0.142, 0.155, 0.17, 0.19):
        r = 0.068 * math.sqrt(max(0.0, 1 - ((0.19 - x) / 0.065) ** 2))
        path.append((x, 0, AZ))
        radii.append((max(r, 0.004), max(r, 0.004) * 1.03))
    for x, r in ((0.23, 0.067), (0.30, 0.063), (0.38, 0.059), (0.45, 0.056), (0.505, 0.058), (0.528, 0.057),
                 (0.545, 0.045)):
        path.append((x, 0, AZ))
        radii.append((r, r * 1.03))
    pipe(b, path, radii, "jersey", segs=28, ref=(0, 0, 1))
    pipe(b, [(0.537, 0, AZ), (0.541, 0, AZ), (0.585, 0, AZ), (0.589, 0, AZ)], [0.043, 0.049, 0.049, 0.042],
         ["jersey_in", "rib", "rib"], segs=40, ribs=[0, 0.05, 0.05, 0], caps=(False, True))

    # ---- mechanical forearm ----
    b.section = "forearms"
    ax = lambda x: V((x, 0, AZ))  # noqa: E731
    pipe(b, [ax(0.455), ax(0.69)], [0.019, 0.019], "joint", segs=16)
    for dy, dz, col in ((-0.021, 0.007, "copper"), (-0.023, -0.005, "cable_red"), (-0.018, -0.015, "copper")):
        cp = [V((x, dy - 0.0025 * math.sin((x - 0.5) * 45), AZ + dz)) for x in np.linspace(0.50, 0.675, 8)]
        pipe(b, cp, [0.0038] * 8, col, segs=8)
    for x0, x1 in ((0.47, 0.578), (0.585, 0.668)):
        for a0, a1 in ((-35, 145), (200, 300)):
            rings = []
            for x in np.linspace(x0, x1, 4):
                r = lerp(0.035, 0.029, (x - 0.47) / 0.2)
                ring = []
                for rr, angs in ((r, np.linspace(a0, a1, 14)), (r - 0.0035, np.linspace(a1, a0, 14))):
                    for a in angs:
                        ring.append(V((x, rr * math.cos(math.radians(a)), AZ + rr * math.sin(math.radians(a)))))
                rings.append(ring)
            loft(b, rings, "mech", cap0=True, cap1=True)
        for xb in (x0 + 0.012, x1 - 0.012):  # panel screws on top
            r = lerp(0.035, 0.029, (xb - 0.47) / 0.2)
            cyl(b, V((xb, 0.012, AZ + r + 0.0003)), (0, 0, 1), 0.0028, 0.002, "joint", segs=8)
    pipe(b, [ax(0.668), ax(0.672), ax(0.684), ax(0.688)], [0.030, 0.032, 0.032, 0.028], "mech_light", segs=24)
    pipe(b, [ax(0.684), ax(0.703)], [0.022, 0.022], "joint", segs=16)

    # ---- mechanical hand (palm down, thumb forward -Y) ----
    b.section = "hands"
    obox(b, (0.742, 0, AZ), (0.088, 0.090, 0.033), "mech", bevel=0.009, segs=3)
    obox(b, (0.739, 0.002, AZ + 0.0175), (0.064, 0.070, 0.006), "mech_light", bevel=0.0025, segs=2)
    obox(b, (0.744, 0, AZ - 0.0168), (0.060, 0.066, 0.004), "joint", bevel=0.0015, segs=1)
    for x, y in ((0.716, -0.027), (0.716, 0.027), (0.762, -0.027), (0.762, 0.027)):
        cyl(b, V((x, y, AZ + 0.0207)), (0, 0, 1), 0.0026, 0.0016, "joint", segs=8)
    cyl(b, V((0.789, 0, AZ)), (0, 1, 0), 0.0092, 0.086, "knob", segs=16)
    for y, k in ((-0.0335, 0.95), (-0.011, 1.0), (0.0115, 0.95), (0.034, 0.80)):
        p, ang = V((0.789, y, AZ)), 0.0
        for i, L in enumerate((0.036, 0.025, 0.019)):
            ang += math.radians(5)
            d = V((math.cos(ang), 0, -math.sin(ang)))
            L *= k
            tip = i == 2
            obox(b, p + d * (0.0085 + L / 2), (L, 0.0175, 0.0165 - 0.001 * i), "mech", R=frame(d),
                 bevel=0.0055 if tip else 0.0035, segs=3 if tip else 2)
            p = p + d * (0.017 + L)
            if not tip:
                cyl(b, p, (0, 1, 0), 0.0068, 0.015, "knob", segs=12)
    base = V((0.712, -0.046, AZ - 0.004))
    cyl(b, base, (0, 0, 1), 0.0105, 0.024, "joint", segs=12)
    d0 = V((0.55, -0.80, -0.22)).normalized()
    p = base
    for i, L in enumerate((0.031, 0.025)):
        d = Matrix.Rotation(math.radians(20 * i), 3, "Z") @ d0
        obox(b, p + d * (0.009 + L / 2), (L, 0.019, 0.017), "mech", R=frame(d),
             bevel=0.0055 if i else 0.0035, segs=3 if i else 2)
        p = p + d * (0.018 + L)
        if i == 0:
            cyl(b, p, frame(d).col[1], 0.0082, 0.018, "joint", segs=12)

    # ---- leg (jogger) ----
    b.section = "pants"
    zs = [0.80, 0.70, 0.60, 0.50, 0.42, 0.34, 0.28, 0.25, 0.228]
    rr = [(.090, .094), (.086, .090), (.080, .083), (.072, .075), (.070, .072), (.068, .069), (.066, .066),
          (.060, .060), (.048, .048)]
    lx = lambda z: lerp(0.105, 0.098, (z - 0.15) / 0.65)  # noqa: E731
    pipe(b, [(lx(z), 0, z) for z in zs], rr, "jersey", segs=28, ref=(0, -1, 0))
    pipe(b, [(lx(z), 0, z) for z in (0.232, 0.229, 0.155, 0.150)], [0.044, 0.052, 0.052, 0.043],
         ["rib", "rib", "jersey_in"], segs=40, ref=(0, -1, 0), ribs=[0, 0.05, 0.05, 0])
    pipe(b, [(0.105, 0, 0.16), (0.105, 0, 0.08)], [0.042, 0.042], "jersey_in", segs=16, ref=(0, -1, 0))

    # ---- chunky sneaker ----
    b.section = "shoes"
    build_shoe(b, V((0.105, -0.045, 0)))
    return [f for f in b.bm.faces if f not in start]


def shoe_outline(c, scale, z_fn, n=40):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        ca, sa = math.cos(a), math.sin(a)
        hx = 0.048 - 0.005 * sa
        ly = 0.150 if sa < 0 else 0.140
        x = hx * math.copysign(abs(ca) ** (2 / 2.6), ca) * scale
        y = ly * math.copysign(abs(sa) ** (2 / 2.6), sa)
        y = (y + 0.02) * scale - 0.02  # shrink toward a point a little behind the middle
        pts.append(V((c.x + x, c.y + y, z_fn(y))))
    return pts


def build_shoe(b, c):
    before = set(b.bm.faces)

    def prof(yl):  # upper height profile: low toe box, high collar
        t = min(1.0, max(0.0, (yl + 0.11) / 0.13))
        return 0.38 + 0.62 * (t * t * (3 - 2 * t))

    rings, names = [], []
    for s, z, nm in ((0.96, 0.0, "sole_dark"), (1.0, 0.006, "sole_dark"), (1.0, 0.012, "sole"),
                     (1.018, 0.026, "sole"), (1.0, 0.042, "sole"), (0.985, 0.046, "shoe")):
        rings.append(shoe_outline(c, s, lambda y, z=z: z))
        names.append(nm)
    for s, f in ((0.98, 0.22), (0.96, 0.45), (0.92, 0.65), (0.86, 0.80), (0.76, 0.90), (0.60, 0.96),
                 (0.40, 1.0)):
        rings.append(shoe_outline(c, s, lambda y, f=f: 0.046 + 0.10 * f * prof(y)))
        names.append("shoe")
    faces = loft(b, rings, names[:-1], cap0=True, cap1=True)
    # colour zones: darker mudguard band (first upper band) -> clean horizontal line
    nper = 40
    band0 = 5 * nper  # bands 5-6: sole top -> lower upper
    for fc in faces[band0:band0 + 2 * nper]:
        b.tag([fc], "shoe_accent")
    obox(b, (c.x, c.y + 0.139, 0.105), (0.03, 0.012, 0.05), "shoe_accent", bevel=0.004, segs=2)  # heel tab
    # toe spring
    for v in {v for fc in b.bm.faces if fc not in before for v in fc.verts}:
        yl = v.co.y - c.y
        if yl < -0.08:
            v.co.z += 0.013 * ((-0.08 - yl) / 0.07) ** 2
    # tongue + laces on the vamp (ray cast onto the upper, below the pant cuff)
    bvh = bvh_of(b)
    down = (0, 0, -1)
    ribbon(b, bvh, [((c.x, c.y + y, 0.145), down) for y in np.linspace(-0.118, -0.012, 10)], 0.032, 0.003,
           "shoe_light")
    bvh = bvh_of(b)
    for y in (-0.100, -0.080, -0.060, -0.040, -0.022):
        ribbon(b, bvh, [((c.x + x, c.y + y, 0.145), down) for x in np.linspace(-0.024, 0.024, 7)], 0.005,
               0.0035, "lace", off=0.0004)


def build_stripes(b):
    """White double lines: collar -> over the shoulder -> sleeve top; pants outer side."""
    b.section = "stripes"
    bvh = bvh_of(b)
    start = set(b.bm.faces)
    for y in (-0.0095, 0.0095):
        ribbon(b, bvh, [((x, y, 1.36), (0, 0, -1)) for x in np.arange(0.100, 0.526, 0.008)], 0.009, 0.0016,
               "white")
        ribbon(b, bvh, [((0.6, y, z), (-1, 0, 0)) for z in np.arange(0.82, 0.234, -0.012)], 0.009, 0.0016,
               "white")
    return [f for f in b.bm.faces if f not in start]


def build_front_details(b):
    b.section = "jacket"
    bvh = bvh_of(b)
    fwd = (0, 1, 0)
    ribbon(b, bvh, [((0, -1, z), fwd) for z in np.arange(0.835, 1.300, 0.010)], 0.0075, 0.0028, "zip")
    loc, nrm, _, _ = bvh.ray_cast(V((0, -1, 1.262)), V(fwd))
    obox(b, loc + V((0, -0.006, 0)), (0.011, 0.006, 0.012), "zip", bevel=0.0015, segs=1)
    obox(b, loc + V((0, -0.0085, -0.015)), (0.008, 0.002, 0.022), "zip", bevel=0.0009, segs=1)
    for s in (1, -1):  # slanted zip pockets
        pts = [(lerp(0.110, 0.140, t) * s, lerp(0.935, 1.040, t)) for t in np.linspace(0, 1, 12)]
        ribbon(b, bvh, [((x, -1, z), fwd) for x, z in pts], 0.012, 0.0010, "rib", off=0.0003)
        bvh2 = bvh_of(b)
        ribbon(b, bvh2, [((x, -1, z), fwd) for x, z in pts], 0.0048, 0.0022, "zip")
        loc, nrm, _, _ = bvh2.ray_cast(V((0.112 * s, -1, 0.94)), V(fwd))
        obox(b, loc + V((0, -0.005, -0.008)), (0.006, 0.0018, 0.016), "zip", bevel=0.0007, segs=1)
    # stand collar, open at the front
    cy = 0.010
    rings = []
    for a in np.linspace(math.radians(-62), math.radians(242), 40):
        rh = V((math.cos(a), math.sin(a), 0))
        back = max(0.0, math.sin(a))
        zt = 1.336 + 0.016 * back
        rb = V((0.090 * math.cos(a), 0.084 * math.sin(a), 0)).length
        rt = rb + 0.005
        c = V((0, cy, 0))
        rings.append([c + rh * rb + V((0, 0, 1.288)), c + rh * rt + V((0, 0, zt)),
                      c + rh * (rt - 0.0035) + V((0, 0, zt + 0.003)), c + rh * (rt - 0.007) + V((0, 0, zt)),
                      c + rh * (rb - 0.007) + V((0, 0, 1.288))])
    loft(b, rings, lambda i, k: "jersey_in" if k in (2, 3) else "jersey", cap0=True, cap1=True)


def build_neck(b):
    b.section = "neck"
    z = 1.250
    for i in range(8):
        cyl(b, V((0, 0, z + 0.0045)), (0, 0, 1), 0.025, 0.009, "joint", segs=18)
        cyl(b, V((0, 0, z + 0.0125)), (0, 0, 1), 0.019, 0.007, "mech", segs=18)
        z += 0.016
    cyl(b, V((0, 0, HEAD_Z - 0.004)), (0, 0, 1), 0.045, 0.008, "joint", segs=24)
    for s in (1, -1):
        p0, p1 = V((s * 0.042, -0.018, 1.27)), V((s * 0.035, -0.012, HEAD_Z - 0.006))
        pm = p0.lerp(p1, 0.55)
        pipe(b, [p0, pm], [0.0075, 0.0075], "mech", segs=12, ref=(1, 0, 0))
        pipe(b, [pm, p1], [0.0045, 0.0045], "mech_light", segs=12, ref=(1, 0, 0))
        pipe(b, [(s * 0.016, -0.034, 1.29), (s * 0.021, -0.040, 1.33), (s * 0.012, -0.030, HEAD_Z - 0.006)],
             [0.004] * 3, "cable_red" if s > 0 else "copper", segs=8, ref=(1, 0, 0))


def mirror_dup(b, faces):
    faces = list(set(faces))
    geom = faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
    ret = bmesh.ops.duplicate(b.bm, geom=geom)
    for g in ret["geom"]:
        if isinstance(g, bmesh.types.BMVert):
            g.co.x = -g.co.x


# =====================================================================
# mesh, materials
# =====================================================================
def to_object(b, gw, gh):
    bm = b.bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f, hint in b.orient:
        if f.is_valid:
            f.normal_update()
            if f.normal.dot(hint) < 0:
                f.normal_flip()
    # glass UVs: planar on the design-size screen, centre band of atlas cell 0
    uvl = bm.loops.layers.uv.new("UVMap")
    eps, band = 0.5 / 1024, (gh / gw) / 2
    for f in bm.faces:
        glass = f[b.part] == PID["glass"]
        for lp in f.loops:
            if not glass:
                lp[uvl].uv = (0.0, 0.0)
                continue
            xd = lp.vert.co.x / S_HEAD
            zd = (lp.vert.co.z - HEAD_Z) / S_HEAD - ZC
            u, v = xd / gw + 0.5, zd / gh + 0.5
            lp[uvl].uv = (eps + u * (0.25 - 2 * eps), 0.5 + 0.5 * (0.5 - band + v * 2 * band))
    part = [f[b.part] for f in bm.faces]
    sect = [f[b.sect] for f in bm.faces]
    me = bpy.data.meshes.new("NekiRobo")
    bm.to_mesh(me)
    bm.free()
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    metal = me.attributes.new("metal", "FLOAT", "FACE")
    for poly, pid in zip(me.polygons, part):
        nm = NAMES[pid]
        metal.data[poly.index].value = METAL.get(nm, 0.0)
        for li in poly.loop_indices:
            ca.data[li].color_srgb = (*COL[nm], 1.0)
        poly.use_smooth = True
        poly.material_index = 1 if nm == "glass" else 0
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find("Col")
    try:
        me.set_sharp_from_angle(angle=math.radians(38))
    except Exception as e:  # noqa: BLE001
        print("sharp-from-angle not available:", e)
    ob = bpy.data.objects.new("NekiRobo", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, part, sect


def body_material():
    mat = bpy.data.materials.new("NekiRobo_Body")
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    col = nt.nodes.new("ShaderNodeVertexColor")
    col.layer_name = "Col"
    met = nt.nodes.new("ShaderNodeAttribute")
    met.attribute_name = "metal"
    rough = nt.nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.62
    rough.inputs["To Max"].default_value = 0.32
    nt.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(met.outputs["Fac"], bsdf.inputs["Metallic"])
    nt.links.new(met.outputs["Fac"], rough.inputs["Value"])
    nt.links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def glass_material(img):
    """A.make_face_material (UV shift by 'expression') + glossy glass instead of pure emission."""
    mat = A.make_face_material(img)
    nt = mat.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.004, 0.006, 0.006, 1)
    p.inputs["Roughness"].default_value = 0.12
    p.inputs["Emission Strength"].default_value = 1.0
    nt.links.new(tex.outputs["Color"], p.inputs["Emission Color"])
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    nt.nodes.remove(em)
    return mat


# =====================================================================
# renders
# =====================================================================
def setup_scene():
    sc = bpy.context.scene
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    try:
        sc.eevee.taa_render_samples = 48
    except Exception:  # noqa: BLE001
        pass
    for name, energy, rot in (("Key", 3.2, (55, 0, -30)), ("Fill", 1.1, (60, 0, 135)), ("Rim", 2.4, (65, 0, 200))):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = tuple(math.radians(a) for a in rot)
        sc.collection.objects.link(lo)
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    bg = sc.world.node_tree.nodes.get("Background") if sc.world.node_tree else None
    if bg:
        bg.inputs["Color"].default_value = (0.62, 0.62, 0.62, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def load_px(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return np.flipud(a.reshape(h, w, 4))


def save_px(arr, path):
    img = bpy.data.images.new("tmp_out", arr.shape[1], arr.shape[0], alpha=False)
    img.pixels.foreach_set(np.flipud(arr).astype(np.float32).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def render_all(ob):
    sc, cam = setup_scene()
    os.makedirs(OUT_DIR, exist_ok=True)
    P = lambda n: os.path.join(OUT_DIR, n)  # noqa: E731
    shoot = A.shoot
    body_c = V((0, 0.0, 0.86))
    head_c = V((0, HEAD_Y + 0.05, HEAD_Z + ZC * S_HEAD))
    shoot(sc, cam, P("full_front.png"), body_c, V((0, -5, 0)), True, scale=1.95, res=(1000, 1000))
    shoot(sc, cam, P("full_threequarter.png"), body_c, V((2.9, -3.8, 0.5)), False, lens=60, res=(900, 1100))
    shoot(sc, cam, P("upper_front.png"), V((0, 0, 1.22)), V((0, -4, 0)), True, scale=1.0, res=(1000, 1000))
    shoot(sc, cam, P("upper_threequarter.png"), V((0.05, 0, 1.24)), V((1.4, -1.8, 0.75)), False, lens=50,
          res=(1000, 1000))
    shoot(sc, cam, P("head_front.png"), head_c, V((0, -3, 0)), True, scale=0.46, res=(900, 900))
    shoot(sc, cam, P("head_threequarter.png"), head_c, V((1.2, -1.5, 0.55)), False, lens=85, res=(900, 900))
    shoot(sc, cam, P("head_back.png"), head_c + V((0, 0, -0.06)), V((-1.2, 2.0, 0.5)), False, lens=70,
          res=(900, 900))
    shoot(sc, cam, P("hand_closeup.png"), V((0.70, 0, AZ)), V((0.30, -0.55, 0.35)), False, lens=50,
          res=(900, 900))
    shoot(sc, cam, P("shoe_closeup.png"), V((0.105, -0.05, 0.08)), V((0.55, -0.65, 0.30)), False, lens=50,
          res=(900, 700))
    views = []
    for name, off in (("front", (0, -5, 0)), ("side", (5, 0, 0)), ("back", (0, 5, 0)), ("side_l", (-5, 0, 0))):
        f = P(f"_4view_{name}.png")
        shoot(sc, cam, f, body_c, V(off), True, scale=1.95, res=(800, 800))
        views.append(load_px(f))
    save_px(np.concatenate(views, axis=1), P("turnaround_4view.png"))
    for name in ("front", "side", "back", "side_l"):
        os.replace(P(f"_4view_{name}.png"), P(f"view_{name}.png"))

    files = []
    for i, name in enumerate(EXPRESSIONS):
        ob["expression"] = i
        ob.update_tag()
        f = P(f"expr_{i}_{name}.png")
        shoot(sc, cam, f, head_c, V((0, -3, 0)), True, scale=0.46, res=(450, 450))
        files.append(f)
    ob["expression"] = 0
    A.make_grid(files, P("expressions_grid.png"))


def write_stats(ob, part, sect, gw, gh):
    me = ob.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    per = {s: 0 for s in SECTIONS}
    for p, si in zip(me.polygons, sect):
        per[SECTIONS[si]] += len(p.vertices) - 2
    bb = [ob.matrix_world @ V(c) for c in ob.bound_box]
    size = [max(v[i] for v in bb) - min(v[i] for v in bb) for i in range(3)]
    lines = [f"object: {ob.name}", f"triangles total: {tris}  (PC main target <= ~30000; Quest later by decimation)"]
    lines += [f"  {k}: {v}" for k, v in per.items()]
    lines += [
        f"vertices: {len(me.vertices)}",
        f"materials: {len(me.materials)} ({', '.join(m.name for m in me.materials)})",
        f"face atlas: face_atlas_v2.png 1024x512, glass {gw * 1000:.0f} x {gh * 1000:.0f} mm (design size), "
        f"head scale {S_HEAD}",
        "expressions: " + ", ".join(f"{i}={n}" for i, n in enumerate(EXPRESSIONS)),
        f"size W x D x H (m): {size[0]:.3f} x {size[1]:.3f} x {size[2]:.3f}",
        f"blender: {bpy.app.version_string}",
    ]
    with open(os.path.join(HERE, "avatar_v2_stats.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    b = Builder()
    build_torso(b)
    right = build_right_side(b)
    right += build_stripes(b)
    mirror_dup(b, right)
    build_front_details(b)
    build_neck(b)
    gw, gh = build_head(b)
    ob, part, sect = to_object(b, gw, gh)
    ob.data.materials.append(body_material())
    img = A.build_atlas(gw * 1000, gh * 1000)
    ob.data.materials.append(glass_material(img))
    ob["expression"] = 0
    write_stats(ob, part, sect, gw, gh)
    render_all(ob)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)


if __name__ == "__main__":
    main()
