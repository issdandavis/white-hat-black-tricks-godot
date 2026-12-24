import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import closest_on_polyline, hand_vert_indices, weld_groups, FINGERS
A_ = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, tn, cfg_path = A_[:5]
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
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
for side,c in cfg.get('arms',{}).items():
    if 'wrist' in c: solve_arm_ik(arm, side, c['wrist'], c.get('pole',[0,0.3,0]))
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg=c['fingers']; set_fingers(arm, side, fg['curls'], fg.get('adduct',0), tuple(fg.get('thumb',(5,4,3,10))))
_b={pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis=_b[pb.name]
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
ae=arm.evaluated_get(dg); be=body.evaluated_get(dg); mev=be.to_mesh()
Mw=np.array(be.matrix_world)
CO=np.array([tuple(v.co) for v in mev.vertices]) @ Mw[:3,:3].T + Mw[:3,3]
me=body.data
hv=hand_vert_indices(me); groups=weld_groups(me,hv)
vg={g.index:g.name for g in body.vertex_groups}
W=[{vg[g.group]:g.weight for g in v.groups if g.group in vg} for v in me.vertices]
A=np.array(ae.matrix_world)
for side in 'lr':
  for f in ['index','middle','ring','pinky']:
    P=ae.pose.bones
    def H(n): return (np.array(ae.matrix_world @ P[n].head)[:3])
    def T_(n): return (np.array(ae.matrix_world @ P[n].tail)[:3])
    ch=[H(f'{f}_0{j}_{side}') for j in (1,2,3)]+[T_(f'{f}_03_{side}')]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[g[0] for g in groups if sum(W[g[0]].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    if len(mem)<10: continue
    # palm direction from posed hand
    fwd=H(f'middle_01_{side}')-H(f'hand_{side}'); acr=H(f'index_01_{side}')-H(f'pinky_01_{side}')
    n=np.cross(fwd,acr); n/=np.linalg.norm(n); pc=(H(f'hand_{side}')+H(f'middle_01_{side}'))/2
    palm=n*np.sign((T_(f'thumb_03_{side}')-pc).dot(n)); dor=-palm
    Ts=[]
    for i in mem:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=dor-d*dor.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=p-c; Ts.append((s, np.degrees(np.arctan2(r.dot(lat), r.dot(dn))), np.hypot(r.dot(lat),r.dot(dn))))
    Ts=np.array(Ts); tip=Ts[:,0].max(); t=Ts[:,0]/tip
    print(side, f)
    for rn,(a0,a1) in {'dorsal':(0,50),'side':(50,130),'palm':(130,181)}.items():
        line=[]
        for tc in np.arange(0.05,0.98,0.05):
            m=(np.abs(t-tc)<0.03)&(np.abs(Ts[:,1])>=a0)&(np.abs(Ts[:,1])<a1)
            line.append('%4.1f'%(np.percentile(Ts[m,2],90)*1000) if m.sum()>=3 else '   .')
        print('  ',rn.ljust(6),' '.join(line))
