import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
A_ = sys.argv[sys.argv.index('--')+1:]
char, blend, clip, tn, cfg_path, side = A_[:6]
cfg = json.load(open(cfg_path)) if cfg_path!='none' else {}
arm, body, clips = load_char_with_anims(blend, f'../anim_out/{char}_tasks_cutscenes_v10.glb')
if clip!='rest':
    set_action(arm, clips[clip]); f0,f1=clips[clip].frame_range
    set_frame(f0+(f1-f0)*float(tn))
else:
    if arm.animation_data: arm.animation_data.action=None
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    bpy.context.view_layer.update()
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
if arm.animation_data: arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis=_b[pb.name]
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg); mev=be.to_mesh()
M=np.array(be.matrix_world)
P=np.array([tuple(v.co) for v in mev.vertices])@M[:3,:3].T+M[:3,3]
me=body.data
hv=list(hand_vert_indices(me)); W=bone_weights(body)
sgn=1.0 if side=='l' else -1.0
A=np.array(arm.matrix_world)
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
# rest hand frame for palm normal sign
HF=HandFrame(arm,side)
print('FILE', blend.split('/')[-1], clip, 'side', side)
for f in ['index','middle','ring','pinky']:
    ch=[bh(f'{f}_0{j}_{side}') for j in (1,2,3)]+[bt(f'{f}_03_{side}')]
    # palm dir of this finger: from rest frame dorsal->palm, rotated? approximate with posed hand: use palm dir from posed wrist
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3]
    # determine palm direction in posed space: palm normal of hand bone
    fwd,palm,acr=axes[side].posed(arm)
    T=[]
    for i in ids:
        p=P[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        pv=np.array(palm); pv=pv-d*pv.dot(d); pv/=np.linalg.norm(pv); lat=np.cross(d,pv); lat/=np.linalg.norm(lat)
        r=p-c; T.append((s, r.dot(lat), r.dot(pv)))
    T=np.array(T); tip=T[:,0].max()
    # joint positions in s
    js=[seg[0]/tip, (seg[0]+seg[1])/tip]
    line=[]; pl=[]
    for tc in np.arange(0.05,1.001,0.03):
        m=np.abs(T[:,0]/tip-tc)<0.016
        if m.sum()<3: line.append('   .   '); pl.append('  . '); continue
        w=(T[m,1].max()-T[m,1].min())*1000
        palm_r=T[m,2].max()*1000; dors_r=-T[m,2].min()*1000
        line.append('%4.1f/%4.1f'%(w,palm_r+dors_r)); pl.append('%4.1f'%palm_r)
    print(f, 'tip %.1f mm joints t=%.2f,%.2f'%(tip*1000, js[0], js[1]))
    print('   t      :', ' '.join('%4.2f   '%tc for tc in np.arange(0.05,1.001,0.03)))
    print('   w/thk  :', ' '.join(line))
    print('   palm r :', ' '.join(pl))
    dl_=[]
    for tc in np.arange(0.05,1.001,0.03):
        m=np.abs(T[:,0]/tip-tc)<0.016
        dl_.append('  . ' if m.sum()<3 else '%4.1f'%(-T[m,2].min()*1000))
    print('   dors r :', ' '.join(dl_))
    # joint angles
    ds=[ch[k+1]-ch[k] for k in range(3)]
    for k in range(2):
        a,b=ds[k]/np.linalg.norm(ds[k]), ds[k+1]/np.linalg.norm(ds[k+1])
        print('   joint',k+1,'bend deg %.1f'%math.degrees(math.acos(np.clip(a.dot(b),-1,1))), 'palm-ward' if np.cross(a,b).dot(np.cross(a,palm))>0 else '?')
