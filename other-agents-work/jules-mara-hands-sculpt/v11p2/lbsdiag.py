import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
A_ = sys.argv[sys.argv.index('--')+1:]
char, blend, clip, tn, cfg_path, side = A_[:6]
cfg = json.load(open(cfg_path)) if cfg_path!='none' else {}
arm, body, clips = load_char_with_anims(blend, f'../anim_out/{char}_tasks_cutscenes_v10.glb')
# rest bone matrices
if arm.animation_data: arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
RB={pb.name: np.array(arm.matrix_world @ pb.matrix) for pb in arm.pose.bones}
MWb=np.array(body.matrix_world)
REST=np.array([tuple(v.co) for v in body.data.vertices])@MWb[:3,:3].T+MWb[:3,3]
# pose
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
_b={pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis=_b[pb.name]
bpy.context.view_layer.update()
PB={pb.name: np.array(arm.matrix_world @ pb.matrix) for pb in arm.pose.bones}
dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg); mev=be.to_mesh()
M=np.array(be.matrix_world)
P=np.array([tuple(v.co) for v in mev.vertices])@M[:3,:3].T+M[:3,3]
W=bone_weights(body); hv=list(hand_vert_indices(body.data))
names=list(PB)
# manual LBS
L=np.zeros_like(REST)
for i in hv:
    acc=np.zeros(3); tw=0
    for n,w in W[i].items():
        if n not in PB: continue
        T=PB[n]@np.linalg.inv(RB[n])
        acc+=w*(T[:3,:3]@REST[i]+T[:3,3]); tw+=w
    L[i]=acc/tw if tw>0 else REST[i]
d=np.linalg.norm(L-P,axis=1)
print('manual LBS vs evaluated: max diff mm on hand %.3f mean %.4f'%(d[hv].max()*1000, d[hv].mean()*1000))
# also check non-hand
nh=[i for i in range(len(P)) if i not in set(hv)]
# compute manual for all? skip
HF=HandFrame(arm,side)
f='index'
ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3]
for i in ids:
    p=REST[i]; s,c,dd,_=closest_on_polyline(p,ch)
    dn=HF.dorsal_n-dd*HF.dorsal_n.dot(dd); dn/=np.linalg.norm(dn)
    v=(p-c).dot(dn)
    if abs(s-seg[0])<0.0015 and v< -0.004:
        print('vert',i,'rest',np.round(p,4),'eval',np.round(P[i],4),'lbs',np.round(L[i],4),'w',{k:round(x,2) for k,x in W[i].items()})
# shape keys?
print('shapekeys', [(k.name,k.value) for k in body.data.shape_keys.key_blocks if k.value>0] if body.data.shape_keys else None)
print('mods', [(m.type, m.show_viewport) for m in body.modifiers])
