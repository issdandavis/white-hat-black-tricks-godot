import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_mesh_upgrade/jules.glb')
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('arm matrix', a.matrix_world)
for n in ['hand_r','middle_01_r','middle_03_r']:
    print(n, a.pose.bones[n].head, a.matrix_world @ a.pose.bones[n].head)
for o in bpy.data.objects:
    if o.type=='MESH':
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
        print(o.name, tuple(round(min(v[i] for v in bb),2) for i in range(3)), tuple(round(max(v[i] for v in bb),2) for i in range(3)))
