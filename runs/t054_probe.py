import bpy
ob = bpy.data.objects["NekiRobo"]; me = ob.data
ca = me.color_attributes["Col"]
for p in me.polygons:
    c = ca.data[p.loop_indices[0]].color_srgb
    if c[0] > 0.9 and c[1] > 0.9 and c[2] > 0.85:
        print("WHITE", round(p.center.x,3), round(p.center.y,3), round(p.center.z,3))
