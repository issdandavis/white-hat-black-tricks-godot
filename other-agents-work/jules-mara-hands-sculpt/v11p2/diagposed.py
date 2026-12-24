import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
A_ = sys.argv[sys.argv.index('--')+1:]
char, blend, clip, tn, cfg_path, side, out = A_[:7]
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
dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg); mev=be.to_mesh()
M=np.array(be.matrix_world)
P=np.array([tuple(v.co) for v in mev.vertices])@M[:3,:3].T+M[:3,3]
R=np.array([tuple(v.co) for v in body.data.vertices])
np.savez(out, posed=P, rest=R)
print('SAVED', out, len(P))
