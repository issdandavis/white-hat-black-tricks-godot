import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load('data/snapcopy_v13_b.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
SP=Samples(C1,TC,3)
s1=L.signed(SP.points(C1),method='rim')[0]
s0=L.signed(SP.points(C0),method='rim')[0]
sv1=L.signed(C1,method='rim')[0]
def edges(C,t): return np.array([np.linalg.norm(C[TC[t][a]]-C[TC[t][(a+1)%3]]) for a in range(3)])*1000
for t in np.unique(SP.ti[s1<-0.005]):
    j=SP.ti==t
    print('tri',t,'now %.2f orig %.2f'%(-s1[j].min()*1000,-s0[j].min()*1000),'corners s',np.round(sv1[TC[t]]*1000,1),'edges orig',np.round(edges(C0,t),1),'now',np.round(edges(C1,t),1))
# global stretch
e0=np.concatenate([np.linalg.norm(C0[TC[:,a]]-C0[TC[:,(a+1)%3]],axis=1) for a in range(3)])
e1=np.concatenate([np.linalg.norm(C1[TC[:,a]]-C1[TC[:,(a+1)%3]],axis=1) for a in range(3)])
r=e1/np.maximum(e0,1e-9)
print('edge stretch ratio pct',np.percentile(r,[0.1,1,50,99,99.9,100]).round(2))
