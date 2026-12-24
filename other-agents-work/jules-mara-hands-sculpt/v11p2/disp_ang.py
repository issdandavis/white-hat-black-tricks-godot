import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
A_=sys.argv[sys.argv.index('--')+1:]
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p)
    body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
    me=body.data; b=me.shape_keys.key_blocks[0]
    M=np.array(body.matrix_world)
    CO=np.array([tuple(b.data[i].co) for i in range(len(me.vertices))])@M[:3,:3].T+M[:3,3]
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    return body, arm, me, CO
body,arm,me,REF=load(A_[0])
hv=list(hand_vert_indices(me)); W=bone_weights(body)
HF=HandFrame(arm,'r')
info={}
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    fw={i: sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3)) for i in hv if REF[i][0]<0}
    ids=[i for i in fw if fw[i]>0.3]
    tmp={}
    for i in ids:
        p=REF[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        r=p-c; u=r.dot(lat); v=r.dot(dn)
        tmp[i]=(s, abs(np.degrees(np.arctan2(u,-v))))  # 0 = palm centre, 180 = dorsal centre (nails at 180)
    tip=max(x[0] for x in tmp.values())
    for i,(s,a) in tmp.items():
        if 0.1 < s/tip < 0.85: info[i]=a
bins=[(0,30,'palmC'),(30,60,'palm'),(60,90,'palmSide'),(90,120,'dorsSide'),(120,150,'dorsal'),(150,181,'dorsC')]
for p in A_[1:]:
    _,_,_,CO=load(p)
    D=(CO-REF)*1000
    line=[]
    for a0,a1,nm in bins:
        ids=[i for i,a in info.items() if a0<=a<a1]
        m=np.mean([np.linalg.norm(D[i]) for i in ids])
        line.append('%s %.2f'%(nm,m))
    print(p.split('/')[-1].ljust(20), ' | '.join(line))
