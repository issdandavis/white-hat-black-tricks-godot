import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
A_ = sys.argv[sys.argv.index('--')+1:]
char, blend, cfg_path = A_[:3]
clip='type_laptop_desk'; tn=0.5
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(blend, f'../anim_out/{char}_tasks_cutscenes_v10.glb')
set_action(arm, clips[clip]); f0,f1=clips[clip].frame_range
set_frame(f0+(f1-f0)*tn)
axes={s:HandAxes(arm,s) for s in 'lr'}
for s, rots in cfg.get('clav', {}).items():
    pb = arm.pose.bones.get(f'clavicle_{s}')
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
        for f, a in fg.get('spread', {}).items():
            pb = arm.pose.bones[f'{f}_01_{s_}']; pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((0,0,1), math.radians(a))
        bpy.context.view_layer.update()
_b={pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis=_b[pb.name]
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg); mev=be.to_mesh()
M=np.array(be.matrix_world)
P=np.array([tuple(v.co) for v in mev.vertices])@M[:3,:3].T+M[:3,3]
W=bone_weights(body)
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
for side in ('l','r'):
 print('SIDE',side)
 print('wrist',np.round(bh('hand_l'),3))
 for f in ['index','middle','ring','pinky','thumb']:
     pts=[bh(f'{f}_0{j}_{side}') for j in (1,2,3)]+[bt(f'{f}_03_{side}')]
     ids=[i for i in range(len(P)) if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3]
     Z=P[ids]; k=np.argmin(Z[:,2])
     seg=[pts[j+1]-pts[j] for j in range(3)]
     pit=[math.degrees(math.asin(s[2]/np.linalg.norm(s))) for s in seg]
     print('  %-6s pts %s pitch %s lowskin %.4f@%s'%(f,' '.join('(%.3f %.3f %.3f)'%tuple(p) for p in pts),[round(p) for p in pit],Z[k,2],np.round(Z[k],3)))
