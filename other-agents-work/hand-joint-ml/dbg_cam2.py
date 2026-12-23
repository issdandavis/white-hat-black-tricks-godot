import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_mesh_upgrade/jules.glb')
for o in bpy.data.objects:
    if o.name.startswith('Icosphere'): o.hide_render=True
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=420; scene.render.resolution_y=420
cam_data=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam', cam_data); scene.collection.objects.link(cam); scene.camera=cam
c=a.matrix_world @ a.pose.bones['middle_01_r'].head
print('target', c, 'cam count', [o.name for o in bpy.data.objects if o.type=='CAMERA'])
loc=c+Vector((0,-0.35,0))
cam.location=loc
cam.rotation_euler=(c-loc).normalized().to_track_quat('-Z','Y').to_euler()
scene.render.filepath='/workspace/hand-joint-ml/preview/dbg.png'
bpy.ops.render.render(write_still=True)
print('saved', cam.location)
