import bpy, sys, json, math
import numpy as np
from mathutils import Quaternion
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
if arm.animation_data: arm.animation_data.action=None
for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'; pb.matrix_basis.identity()
bpy.context.view_layer.update()
axes={s:HandAxes(arm,s) for s in 'lr'}
for s in 'lr':
    tip0 = bone_pos(arm, f'middle_03_{s}', True)
    palm = axes[s].posed(arm)[1]
    set_fingers(arm, s, {f:[30,40,20] for f in ('index','middle','ring','pinky')}, 0, (0,0,0,0))
    tip1 = bone_pos(arm, f'middle_03_{s}', True)
    print('PALMCHECK', s, 'tip move along palm', round(float(np.dot(tip1-tip0, palm)),4), 'palm', np.round(palm,2))
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    bpy.context.view_layer.update()
