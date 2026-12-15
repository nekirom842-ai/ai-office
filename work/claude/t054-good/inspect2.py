import bpy, numpy as np, math
from mathutils import Matrix, Vector
ob = bpy.data.objects["NekiRobo_Quest"]; arm = ob.parent
n=len(ob.data.vertices)
def bbox(tag):
    dg=bpy.context.evaluated_depsgraph_get(); me=ob.evaluated_get(dg).to_mesh()
    e=np.empty(n*3); me.vertices.foreach_get("co",e); e=e.reshape(-1,3); print("INS", tag, e.min(0).round(3), e.max(0).round(3)); ob.evaluated_get(dg).to_mesh_clear(); return e
a=bbox("tpose")
pb=arm.pose.bones["leftUpperArm"]; pb.rotation_mode="XYZ"; pb.rotation_euler=(0,0,math.radians(-60)); bpy.context.view_layer.update()
b=bbox("posed")
d=np.abs(a-b).max(1); print("INS moved verts", (d>1e-4).sum(), "last-layer range moved", (d[-8*21:]>1e-4).sum())
vg={g.index:g.name for g in ob.vertex_groups}
v=ob.data.vertices[n-1]; print("INS lastvert groups", [(vg[g.group],round(g.weight,3)) for g in v.groups])
v=ob.data.vertices[n-8*21]; print("INS firstlayer groups", [(vg[g.group],round(g.weight,3)) for g in v.groups])
