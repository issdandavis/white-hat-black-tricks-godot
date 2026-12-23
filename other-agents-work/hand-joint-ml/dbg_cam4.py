import bpy, json
from mathutils import Quaternion
L=json.load(open('pose_library_jules.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=L['source_mesh'])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('action', a.animation_data.action if a.animation_data else None, 'nla', [t.name for t in a.animation_data.nla_tracks] if a.animation_data else None)
print('before', a.pose.bones['middle_01_r'].head)
bpy.context.view_layer.update()
print('after', a.pose.bones['middle_01_r'].head)
for bn, r in L['poses']['ml_fist']['bones'].items():
    q=r['quat_xyzw']; pb=a.pose.bones.get(bn)
    pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Quaternion((q[3],q[0],q[1],q[2]))
bpy.context.view_layer.update()
print('fist', a.pose.bones['middle_01_r'].head, a.pose.bones['middle_03_r'].tail)
