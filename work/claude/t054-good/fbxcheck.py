import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=r"C:/Users/hazam/ai-workspace/work/t054-nekirrobo-3d/rig/nekirrobo_quest.fbx")
for o in bpy.data.objects:
    if o.type == "MESH":
        me=o.data; print("FBXC", o.name, "tris", sum(len(p.vertices)-2 for p in me.polygons), "mats", len(me.materials),
          "keys", [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else None)
    else: print("FBXC", o.type, o.name, len(o.data.bones) if o.type=="ARMATURE" else "")
