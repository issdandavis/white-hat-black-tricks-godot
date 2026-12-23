import numpy as np, sys, time
sys.path.insert(0,'.')
import solve10
from solve10 import TriSearch
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
S=TriSearch(V,T)
SP=Samples(C,TC,3)
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
t0=time.time()
for t in list(np.unique(b))[:10]:
    j=np.where(SP.ti==t)[0]
    r=S.candidates(C[TC[t]],SP.bw[j],L,0.0012)
    best=min(r,key=lambda x:x[0]) if r else None
    print(t,'best',None if best is None else (round(best[0]*1000,1),best[1].round(2)),'dbg44',round(out[int(t)]['dmin']*1000,1) if int(t) in out else None, 'ncand',len(r))
print('time',time.time()-t0)
