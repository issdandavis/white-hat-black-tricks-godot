import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
A_ = sys.argv[sys.argv.index('--')+1:]
char, blend, clip, tn, cfg_path, side = A_[:6]
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(blend, f'../anim_out/{char}_tasks_cutscenes_v10.glb')
set_action(arm, clips[clip]); f0,f1=clips[clip].frame_range
set_frame(f0+(f1-f0)*float(tn))
axes={s:HandAxes(arm,s) for s in 'lr'}
for s, rots in cfg.get('clav', {}).items():
    pb = arm.pose.bones.get(f'clavicle_{s}')
    if pb is None: continue
    pb.rotation_mode='QUATERNION'
    for ax,ang in rots:
        v={'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax]
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(v, math.radians(ang))
bpy.context.view_layer.update()
for s_, c in cfg.get('arms', {}).items():
    if 'wrist' in c: solve_arm_ik(arm, s_, c['wrist'], c.get('pole', [0, 0.3, 0]))
    if 'fwd' in c: orient_hand(arm, s_, axes[s_], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg=c['fingers']; set_fingers(arm, s_, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
bpy.context.view_layer.update()
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
for cam in cfg['cams']:
    cp=np.array(cam['pos'])
    out=[]
    for f in ['index','middle','ring','pinky']:
        a=bh(f'{f}_01_{side}'); b=bt(f'{f}_03_{side}')
        d=b-a; d/=np.linalg.norm(d)
        v=cp-(a+b)/2; v/=np.linalg.norm(v)
        out.append('%s %.0f'%(f, math.degrees(math.acos(abs(d.dot(v))))))
    print(cam['name'], 'angle between finger axis and view dir (90=side-on, 0=end-on):', ', '.join(out))
# palm normal vs view

fw,pm,ac=axes[side].posed(arm)
print('hand', np.round(bh('hand_'+side),3), 'mid tip', np.round(bt('middle_03_'+side),3), 'palm n', np.round(pm,2), 'fwd', np.round(fw,2))
for f in ['index','middle','ring','pinky','thumb']:
    print(f, 'mcp', np.round(bh(f+'_01_'+side),3), 'tip', np.round(bt(f+'_03_'+side),3))

for cam in cfg['cams']:
    cp=np.array(cam['pos'])
    v=cp-bh('hand_'+side); v/=np.linalg.norm(v)
    print(cam['name'], 'palm-normal vs view dir deg %.0f (0 = palm faces camera)'%math.degrees(math.acos(np.clip(np.dot(pm,v),-1,1))), 'fwd vs view %.0f'%math.degrees(math.acos(np.clip(np.dot(fw,v),-1,1))))
