import bpy, sys, numpy as np, json
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
A_ = sys.argv[sys.argv.index('--')+1:]
blend, anim, clip, tn, cfgp = A_[:5]
arm, body, clips = load_char_with_anims(blend, anim)
set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
set_frame(f0 + (f1 - f0) * float(tn))
cfg = json.load(open(cfgp))
for s, rots in cfg.get('clav', {}).items():
    pb = arm.pose.bones.get(f'clavicle_{s}')
    pb.rotation_mode='QUATERNION'
    for ax, ang in rots:
        v = {'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax]
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(v, math.radians(ang))
bpy.context.view_layer.update()
axes = {s: HandAxes(arm, s) for s in 'lr'}
for side, c in cfg.get('arms', {}).items():
    if 'wrist' in c: solve_arm_ik(arm, side, c['wrist'], c.get('pole', [0, 0.3, 0]))
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg = c['fingers']; set_fingers(arm, side, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
bpy.context.view_layer.update()
for s in 'lr':
    fwd, palm, acr = axes[s].posed(arm)
    print('HINFO', s, 'wrist', np.round(bone_pos(arm, f'hand_{s}'),3).tolist(), 'mid01', np.round(bone_pos(arm, f'middle_01_{s}'),3).tolist(), 'midtip', np.round(bone_pos(arm, f'middle_03_{s}', True),3).tolist(), 'fwd', np.round(fwd,2).tolist(), 'palm', np.round(palm,2).tolist(), 'acr', np.round(acr,2).tolist())
