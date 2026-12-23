import numpy as np, sys, time
sys.path.insert(0,'.')
from solve10 import TriSearch
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs, tri_tri
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
S=TriSearch(V,T)
SP=Samples(C,TC,3)
t=int(np.unique(b)[5]); tri=C[TC[t]]
j=np.where(SP.ti==t)[0]; bary=SP.bw[j]
cc=tri.mean(0); rr=np.linalg.norm(tri-cc,axis=1).max()
cand=np.array(S.tree.query_ball_point(cc, rr+S.brmax+0.032),int)
dd=np.linalg.norm(S.bc[cand]-cc,axis=1)
cand2=cand[dd<=rr+S.br[cand]+0.032]
print('cand',len(cand),len(cand2))
D_=S.dirs; steps=np.arange(0.0005,0.0301,0.0005)
nd,ns,nc=len(D_),len(steps),len(cand2)
t0=time.time()
P=tri[None,None]+steps[None,:,None,None]*D_[:,None,None,:]
B=V[T[cand2]]
BB=np.broadcast_to(B[None,None],(nd,ns,nc,3,3)).reshape(-1,3,3)
QQ=np.broadcast_to(P[:,:,None],(nd,ns,nc,3,3)).reshape(-1,3,3)
hit=tri_tri(BB,QQ).reshape(nd,ns,nc).any(2)
print('tri',time.time()-t0,'ok',(~hit).sum(),'of',hit.size)
ok=~hit
idx=np.argwhere(ok)
pts=np.einsum('mk,dnkj->dnmj',bary,P)[idx[:,0],idx[:,1]].reshape(-1,3)
print('pts',len(pts))
t0=time.time()
s=L.signed(pts,method='rim')[0]
print('signed',time.time()-t0)
