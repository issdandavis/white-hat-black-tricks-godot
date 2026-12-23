import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_mesh_upgrade/jules.glb')
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for b in a.pose.bones:
    b.rotation_mode='QUATERNION'
bpy.context.view_layer.update()
print('after update', a.pose.bones['middle_01_r'].head, a.data.bones['middle_01_r'].head_local)
