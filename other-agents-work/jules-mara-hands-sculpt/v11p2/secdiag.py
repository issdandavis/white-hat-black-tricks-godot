import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
exec(open('lbsdiag.py').read().split('# manual LBS')[0])
HF=HandFrame(arm,side)
f=A_[6] if len(A_)>6 else 'index'
# posed chain
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
pch=[bh(f'{f}_0{j}_{side}') for j in (1,2,3)]+[bt(f'{f}_03_{side}')]
rch=HF.chains[f]
ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3]
fwd,palm,acr=axes[side].posed(arm)
def coords(Pp, ch, pn):
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    out=[]
    for i in ids:
        p=Pp[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        pv=pn-d*pn.dot(d); pv/=np.linalg.norm(pv); lat=np.cross(d,pv); lat/=np.linalg.norm(lat)
        r=p-c; out.append((s, r.dot(lat), r.dot(pv), i))
    return np.array(out)
RP=coords(REST, rch, HF.palm_n); PP=coords(P, pch, np.array(palm))
for jt in (1,2):
    js=sum(np.linalg.norm(rch[k+1]-rch[k]) for k in range(jt))
    print('== joint',jt,'s %.1f'%(js*1000))
    for b0 in np.arange(-6,6.1,1.0):
        mr=np.abs(RP[:,0]-(js+b0/1000))<0.0006
        mp=np.abs(PP[:,0]-(js+b0/1000))<0.0006
        if mr.sum()==0: continue
        # palm-most: lowest v (palm is +pv)
        kr=np.argsort(-RP[mr,2])[:3]; kp=np.argsort(-PP[mp,2])[:3]
        print(' ds %+4.1f rest palm-most v: %s | posed palm-most v: %s | rest ids %s posed ids %s'%(b0, np.round(np.sort(RP[mr,2])[-3:][::-1]*1000,1), np.round(np.sort(PP[mp,2])[-3:][::-1]*1000,1), [int(x) for x in RP[mr][kr,3]], [int(x) for x in PP[mp][kp,3]]))
