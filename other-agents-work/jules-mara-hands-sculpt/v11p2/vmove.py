import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
exec(open('lbsdiag.py').read().split('# manual LBS')[0])
HF=HandFrame(arm,side)
f=A_[6] if len(A_)>6 else 'index'
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
pch=[bh(f'{f}_0{j}_{side}') for j in (1,2,3)]+[bt(f'{f}_03_{side}')]
rch=HF.chains[f]
ids=sorted(set(i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3))
fwd,palm,acr=axes[side].posed(arm)
def coords(Pp, ch, pn):
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    out={}
    for i in ids:
        p=Pp[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        pv=pn-d*pn.dot(d); pv/=np.linalg.norm(pv); lat=np.cross(d,pv); lat/=np.linalg.norm(lat)
        r=p-c; out[i]=(s, r.dot(lat), r.dot(pv))
    return out
RP=coords(REST, rch, HF.palm_n); PP=coords(P, pch, np.array(palm))
me=body.data
for jt in (1,2):
    js=sum(np.linalg.norm(rch[k+1]-rch[k]) for k in range(jt))
    print('== joint',jt)
    rows=[]
    for i in ids:
        s,u,v=RP[i]
        if abs(s-js)<0.0045:
            s2,u2,v2=PP[i]
            rows.append((s*1000, u*1000, v*1000, s2*1000, v2*1000, i, '/'.join('%.2f'%W[i].get(f"{f}_0{j}_{side}",0) for j in (1,2,3))))
    for r in sorted(rows):
        print('  rest s %5.1f u %5.1f v %5.1f | posed s %5.1f v %5.1f | dv %+5.1f id %d w %s'%(r[0],r[1],r[2],r[3],r[4],r[4]-r[2],r[5],r[6]))
