import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
cfg = json.load(open(a[3]))
arm, body, clips = load_char_with_anims(a[0], a[1])
set_action(arm, clips[a[2]]); f0, f1 = clips[a[2]].frame_range
set_frame(f0 + (f1 - f0) * 0.3)
axes = {s: HandAxes(arm, s) for s in 'lr'}
for side, c in cfg.get('arms', {}).items():
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    print('DBG after orient', side, [np.round(v,3).tolist() for v in axes[side].posed(arm)], 'pb', arm.pose.bones[f'hand_{side}'].rotation_quaternion[:])
_b = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis = _b[pb.name]
bpy.context.view_layer.update()
print('DBG after detach', [np.round(v,3).tolist() for v in axes['r'].posed(arm)], 'action', arm.animation_data.action)
