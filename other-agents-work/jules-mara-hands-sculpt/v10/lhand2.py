import bpy, sys, json, math
import numpy as np
from mathutils import Quaternion
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a=sys.argv[sys.argv.index('--')+1:]
char, anim, cfg_path, side = a[:4]
cfg=json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips['talk_excited_explain']); f0,f1=clips['talk_excited_explain'].frame_range; set_frame(f0+(f1-f0)*0.5)
axes={s:HandAxes(arm,s) for s in 'lr'}
for s_, rots in cfg.get('clav', {}).items():
    pb = arm.pose.bones[f'clavicle_{s_}']; pb.rotation_mode='QUATERNION'
    for ax, ang in rots:
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion({'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax], math.radians(ang))
bpy.context.view_layer.update()
for s, c in cfg.get('arms', {}).items():
    if 'wrist' in c: solve_arm_ik(arm, s, c['wrist'], c.get('pole', [0,0.3,0]))
    if 'fwd' in c: orient_hand(arm, s, axes[s], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg=c['fingers']; set_fingers(arm, s, fg['curls'], fg.get('adduct',0), tuple(fg.get('thumb',(5,4,3,10))))
fwd,palm,acr=axes[side].posed(arm)
print('LAXIS',side,'fwd',np.round(fwd,3),'palm',np.round(palm,3),'wrist',np.round(bone_pos(arm,f'hand_{side}'),3))
for f in ['index','middle','ring','pinky','thumb']:
    pts=[bone_pos(arm,f'{f}_0{j}_{side}') for j in (1,2,3)]+[bone_pos(arm,f'{f}_03_{side}',True)]
    P=np.array(pts); d=P[-1]-P[0]; d=d/np.linalg.norm(d)
    print('LFING',f,'tip-knuckle dz mm',round((P[-1,2]-P[0,2])*1000,1),'dir',np.round(d,2), 'pitch deg', round(math.degrees(math.asin(d[2])),1))
