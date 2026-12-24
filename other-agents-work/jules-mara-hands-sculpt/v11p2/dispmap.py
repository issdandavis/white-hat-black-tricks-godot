import bpy, sys
import numpy as np
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
A_=sys.argv[sys.argv.index('--')+1:]
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p)
    body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    me=body.data; b=me.shape_keys.key_blocks[0]
    M=np.array(body.matrix_world)
    CO=np.array([tuple(b.data[i].co) for i in range(len(me.vertices))])@M[:3,:3].T+M[:3,3]
    return body, arm, me, CO
body,arm,me,REF=load(A_[0])
hv=list(hand_vert_indices(me)); W=bone_weights(body)
HF=HandFrame(arm,'r')
params={}
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    fw={i: sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3)) for i in hv if REF[i][0]<0}
    ids=[i for i in fw if fw[i]>0.3]
    info={}
    for i in ids:
        p=REF[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
        r=p-c; v=r.dot(dn)
        rr=np.linalg.norm(r-d*r.dot(d))
        info[i]=(s, np.degrees(np.arccos(np.clip(-v/max(rr,1e-9),-1,1))), fw[i])
    tip=max(x[0] for x in info.values())
    params[f]=(info,tip)
for p in A_[1:]:
    _,_,_,CO=load(p)
    D=np.linalg.norm(CO-REF,axis=1)*1000
    print('=====', p.split('/')[-1], 'vs', A_[0].split('/')[-1])
    for f,(info,tip) in params.items():
        tb=np.arange(0.0,0.95,0.05)
        palm=[];dors=[];palmmax=[]
        for tc in tb:
            pp=[D[i] for i,(s,ang,w) in info.items() if tc<=s/tip<tc+0.05 and ang<60]
            dd=[D[i] for i,(s,ang,w) in info.items() if tc<=s/tip<tc+0.05 and ang>120]
            palm.append(np.mean(pp) if pp else np.nan); palmmax.append(np.max(pp) if pp else np.nan)
            dors.append(np.mean(dd) if dd else np.nan)
        print(f, 'palm mean disp mm by t:', ' '.join('%4.2f'%x for x in palm))
        print(f, 'palm max  disp mm by t:', ' '.join('%4.2f'%x for x in palmmax))
        print(f, 'dors mean disp mm by t:', ' '.join('%4.2f'%x for x in dors))
