import bpy, sys
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.import_scene.gltf(filepath=a[0]); who=a[1]
rig=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
print('action', rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
for b in rig.pose.bones:
    if b.name in ('pelvis','spine_02','spine_03','neck_01','head','upperarm_l','upperarm_r','hand_l','hand_r'):
        print(b.name, 'head', np.round(rig.matrix_world@b.head,3), 'quat', np.round(b.rotation_quaternion,3))
for b in rig.data.bones:
    if b.name in ('head','upperarm_l','hand_l','pelvis'):
        print('REST', b.name, np.round(rig.matrix_world@b.head_local,3))
