import bpy, numpy as np
ob = bpy.data.objects["NekiRobo_Quest"]
k = ob.data.shape_keys
print("INS ref", k.reference_key.name, "use_rel", k.use_relative, "active", ob.active_shape_key_index, "show_only", ob.show_only_shape_key)
for kb in k.key_blocks: print("INS", kb.name, kb.value, kb.relative_key.name, kb.slider_min, kb.slider_max, kb.mute)
n=len(ob.data.vertices); co=np.empty(n*3); ob.data.vertices.foreach_get("co",co)
b0=np.empty(n*3); k.key_blocks[0].data.foreach_get("co",b0)
print("INS co-basis", abs(co-b0).max())
dg=bpy.context.evaluated_depsgraph_get(); me=ob.evaluated_get(dg).to_mesh()
e=np.empty(n*3); me.vertices.foreach_get("co",e); print("INS eval bbox", e.reshape(-1,3).min(0), e.reshape(-1,3).max(0))
