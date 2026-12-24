import bpy, sys, json, math
from mathutils import Quaternion
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
import numpy as np
char, anim, clip, tn, cfg_path = sys.argv[sys.argv.index('--')+1:][:5]
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
set_frame(f0 + (f1 - f0) * float(tn))
axes = {s: HandAxes(arm, s) for s in 'lr'}
for s_, rots in cfg.get('clav', {}).items():
    pb = arm.pose.bones[f'clavicle_{s_}']; pb.rotation_mode = 'QUATERNION'
    for ax, ang in rots:
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion({'x': (1,0,0), 'y': (0,1,0), 'z': (0,0,1)}[ax], math.radians(ang))
bpy.context.view_layer.update()
for side, c in cfg.get('arms', {}).items():
    if 'wrist' in c: solve_arm_ik(arm, side, c['wrist'], c.get('pole', [0, 0.3, 0]))
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg = c['fingers']; set_fingers(arm, side, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
bpy.context.view_layer.update()
out={}
for s in 'lr':
    out[s]={f:[round(float(x),4) for x in bone_pos(arm,f'{f}_03_{s}',True)] for f in ['index','middle','ring','pinky','thumb']}
    out[s]['wrist']=[round(float(x),4) for x in bone_pos(arm,f'hand_{s}')]
print('POSETIPS', json.dumps(out))
