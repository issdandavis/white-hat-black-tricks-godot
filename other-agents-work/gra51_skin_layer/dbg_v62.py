import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastlayer import SkinLayer
from solve2 import Samples
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
LB=SkinLayer(V,T); SP=Samples(C,TC,3)
inv,CW,TW=weld(C,TC); fw=inv[TC]
cands=np.load('data/dbg_v57_cands.npy',allow_pickle=True).item()
P=SP.points(C); s=LB.signed(P,method='rim')[0]
for t in sorted(cands, key=lambda t: s[SP.ti==t].min())[:14]:
    j=np.where(SP.ti==t)[0]
    cs=sorted(cands[t],key=lambda x:x[0])
    # distinct directions among near-shortest
    dm=cs[0][0]
    near=[x for x in cs if x[0]<=dm+0.003]
    print('tri',t,'min s %.2f'%(s[j].min()*1000),'corners s',np.round(s[j][:3]*1000,1),'ncand',len(cs),'best %.1f'%(dm*1000),np.round(cs[0][1],2),'near dirs:',[ (round(x[0]*1000,1),np.round(x[1],2).tolist()) for x in near[:6]])
# vertex positions of deep tris
for t in [2234,2235]:
    print(t, np.round(C[TC[t]],3).tolist(), 'edges mm', np.round([np.linalg.norm(C[TC[t][a]]-C[TC[t][(a+1)%3]])*1000 for a in range(3)],1))
