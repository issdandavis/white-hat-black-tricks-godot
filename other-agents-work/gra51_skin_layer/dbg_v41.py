import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import winding_batch
from skinclip import weld
from solve2 import Samples
from fastlayer import SkinLayer
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TWc=weld(C,TC); nw=len(CW)
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]])
NW=np.zeros((nw,3)); fw=inv[TC]
for k in range(3): np.add.at(NW,fw[:,k],fn)
NW/=np.linalg.norm(NW,axis=1,keepdims=True)+1e-12
SP=Samples(C,TC,2); P=SP.points(C)
s=L.signed(P,method='rim')[0]
ins=P[s<0]
tree=cKDTree(CW)
dd,vi=tree.query(ins); vi=np.unique(vi)
ts=np.arange(0.0003,0.012,0.0003)
for eps in [1e-4,3e-4]:
    wv=winding_batch(CW[vi]+eps*NW[vi],CW,TWc)
    print('eps',eps,'winding at +NW side: inside',(np.abs(wv)>0.5).sum(),'of',len(vi), 'mean |w|',np.abs(wv).mean())
for nm,sg in [('+NW',1),('-NW',-1)]:
    Q=(CW[vi][:,None,:]+ts[None,:,None]*sg*NW[vi][:,None,:]).reshape(-1,3)
    w=np.abs(winding_batch(Q,CW,TWc)).reshape(len(vi),len(ts))
    print(nm,'mean |w| by t mm:')
    print(np.round(ts*1000,1))
    print(np.round(w.mean(0),2))
