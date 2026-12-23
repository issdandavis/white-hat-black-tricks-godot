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
def reset():
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'; pb.matrix_basis.identity()
    bpy.context.view_layer.update()
reset()
for c in ([20,20,20],[25,35,15],[45,70,35]):
    reset()
    set_fingers(arm, 'r', {f: c for f in ('index','middle','ring','pinky')}, 0, (20,20,20,0))
    out=[]
    for f in ('index','middle'):
        for j in (1,2,3):
            pb=arm.pose.bones[f'{f}_0{j}_r']
            q=pb.rotation_quaternion
            # swing-twist about X
            tw = math.degrees(2*math.atan2(q.x, q.w))
            out.append(f'{f}{j}:{tw:.1f}')
    print('TWIST', c, ' '.join(out))
