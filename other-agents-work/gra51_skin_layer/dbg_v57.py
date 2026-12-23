import numpy as np, sys, time
sys.path.insert(0,'.')
import solve10
from solve10 import TriSearch, solve10 as S
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
LB=SkinLayer(V,T); body=TriMesh(V,T)
SP=Samples(C,TC,3)
P=SP.points(C); s=LB.signed(P,method='rim')[0]
a,b=overlap_pairs(body,TriMesh(C,TC))
gap=0.0012
active=sorted(set(b.tolist())|set(np.unique(SP.ti[s<gap]).tolist()))
print('active',len(active),flush=True)
search=TriSearch(V,T,n_dir=48)
out={}
t0=time.time()
for t in active:
    j=np.where(SP.ti==t)[0]
    out[t]=search.candidates(C[TC[t]],SP.bw[j],LB,gap)
print('time',time.time()-t0,flush=True)
np.save('data/dbg_v57_cands.npy',out,allow_pickle=True)
mins=[min(c[0] for c in v)*1000 for v in out.values() if v]
print('mins mm',np.round(np.percentile(mins,[0,25,50,75,100]),1),'nocand',sum(1 for v in out.values() if not v))
