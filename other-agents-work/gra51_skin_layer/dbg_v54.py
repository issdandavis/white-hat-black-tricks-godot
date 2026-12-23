import numpy as np, sys
sys.path.insert(0,'.')
from solve10 import TriSearch
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
S=TriSearch(V,T,n_dir=48)
SP=Samples(C,TC,3)
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
for t in [2234,2235,2239,2264,7375]:
    j=np.where(SP.ti==t)[0]
    r=S.candidates(C[TC[t]],SP.bw[j],L,0.0012)
    r=sorted(r,key=lambda x:x[0])
    print('tri',t,'ncand',len(r),'dbg44',round(out[t]['dmin']*1000,1),np.round(out[t]['all'][0][1],2))
    for d,dr in r[:6]:
        print('    ',round(d*1000,1),dr.round(2))
