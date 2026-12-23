import bpy, sys, numpy as np
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
rig=[o for o in bpy.data.objects if o.type=="ARMATURE"][0]
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH": continue
    me=o.data; X=np.array([o.matrix_world@v.co for v in me.vertices])
    sk=me.shape_keys.key_blocks if me.shape_keys else []
    print("OBJ",o.name,len(X),"tris~",sum(len(p.vertices)-2 for p in me.polygons),"min",X.min(0).round(3),"max",X.max(0).round(3),"mats",[m.name for m in me.materials],"sk",len(sk))
    if len(sk)>1: print("  SK",[k.name for k in sk])
b=rig.data.bones["head"]; print("HEAD",(rig.matrix_world@b.head_local).to_tuple(3),(rig.matrix_world@b.tail_local).to_tuple(3))
print("BONES",len(rig.data.bones))
print("ANIMS",[a.name for a in bpy.data.actions][:40])
