import os, sys, bpy, bmesh
HERE = r"C:/Users/hazam/ai-workspace/work/t054-nekirrobo-3d"
sys.path.insert(0, HERE)
import build_avatar as A, build_avatar_v2 as B
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
b = B.Builder(); B.build_torso(b); r = B.build_right_side(b); r += B.build_stripes(b); B.mirror_dup(b, r)
B.build_front_details(b); B.build_neck(b); gw, gh = B.build_head(b)
ob, part, sect = B.to_object(b, gw, gh)
me = ob.data
sf = [p for p in me.polygons if p.material_index == 1]
print("PROBE screen faces", len(sf), "tris", sum(len(p.vertices)-2 for p in sf), "gw gh", gw, gh)
vs = set(v for p in sf for v in p.vertices)
xs = [me.vertices[i].co for i in vs]
print("PROBE bbox", [min(c[k] for c in xs) for k in range(3)], [max(c[k] for c in xs) for k in range(3)])
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
sel = [f for f in bm.faces if f.material_index == 1]
edges = set(e for f in sel for e in f.edges)
bnd = [e for e in edges if sum(1 for f in e.link_faces if f.material_index == 1) == 1]
shared = [e for e in bnd if len(e.link_faces) > 1]
print("PROBE boundary edges", len(bnd), "shared with body", len(shared), "S_HEAD", B.S_HEAD, "HEAD_Z", B.HEAD_Z, "ZC", B.ZC)
