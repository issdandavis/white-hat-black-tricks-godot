import numpy as np, sys
sys.path.insert(0,'.')
import solve5 as S5
from solve5 import solve5, ClosedField
from fastlayer import SkinLayer
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); vl=L.lab[L.inv]
cloths={c:(D[c+'|idle'][54].astype(float),D[c+'|tris']) for c in ['Jules_Hoodie','Jules_Jeans']}
snaps=[]
od=S5.distribute
def dist(need,dirs,SPinv,nw,step_max):
    r=od(need,dirs,SPinv,nw,step_max); snaps.append(('dist',need.copy(),dirs.copy())); return r
S5.distribute=dist
V2,C2,hist,res=solve5(L,V,T,cloths,gap=0.001,skin_share=1.0,verbose=True,max_iter=4)
mv=V2-V; ml=np.linalg.norm(mv,axis=1)
print('moved verts',int((ml>1e-6).sum()),'by comp',{int(c):int(((ml>1e-6)&(vl==c)).sum()) for c in set(vl.tolist())})
for c,(C,TC) in cloths.items():
    F=ClosedField(C,TC)
    s0=F.signed(V)[0]; s1=F.signed(V2)[0]
    ins=s0<0
    print(c,'hand verts inside before',int(ins.sum()),'after',int((s1<0).sum()),' depth before mm',round(s0.min()*1000,2),'after',round(s1.min()*1000,2))
    # displacement of inside verts projected on push dir
    s,CP,dv=F.signed(V)
    pr=np.einsum('ij,ij->i',mv,dv)
    print('   inside verts: mean move along push dir mm',round(pr[ins].mean()*1000,3),'mean |move| mm',round(ml[ins].mean()*1000,3))
for sn in snaps[:1]:
    need=sn[1]; print('first distribute: samples need>0',int((need>0).sum()),'need mm pct',np.percentile(need[need>0]*1000,[50,90,100]).round(2))
np.savez('data/dbg_v5steps.npz',V0=V,V=V2)
