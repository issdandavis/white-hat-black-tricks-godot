import numpy as np, sys, time
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs, tri_tri
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
t=int(np.unique(b)[5])
tri=C[TC[t]]
bc=V[T].mean(1); tree=cKDTree(bc)
br=np.linalg.norm(V[T]-bc[:,None],axis=2).max(1).max()
cc=tri.mean(0); rr=np.linalg.norm(tri-cc,axis=1).max()
cand=np.array(tree.query_ball_point(cc, rr+br+0.032),int)
print('cand',len(cand))
SP=Samples(C,TC,3); j=np.where(SP.ti==t)[0]; bary=SP.bw[j]
P3=tri+np.array([0,0,0.001])
t0=time.time()
for i in range(20):
    Q=np.broadcast_to(P3,(len(cand),3,3)); hit=tri_tri(V[T[cand]],Q)
print('tri_tri per call', (time.time()-t0)/20)
t0=time.time()
for i in range(20):
    pts=np.einsum('mk,kd->md',bary,P3); s=L.signed(pts,method='rim')[0]
print('signed per call',(time.time()-t0)/20, len(bary))
# batch
P=tri[None]+np.linspace(0,0.03,60)[:,None,None]*np.array([0,0,1.])[None,None]
t0=time.time()
BB=np.broadcast_to(V[T[cand]][None],(60,len(cand),3,3)).reshape(-1,3,3)
QQ=np.broadcast_to(P[:,None],(60,len(cand),3,3)).reshape(-1,3,3)
hit=tri_tri(BB,QQ)
print('batch 60',time.time()-t0)
