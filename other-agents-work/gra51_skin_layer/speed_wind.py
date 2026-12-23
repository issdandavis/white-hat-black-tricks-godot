import numpy as np, sys, time
sys.path.insert(0,'.')
from fastlayer import winding_batch
from skinclip import weld
from fastgeom import TriMesh
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
inv,CW,TW=weld(C,TC)
M=TriMesh(C,TC)
t=time.time(); d,CP,fi,reg=M.closest(V); print('closest',time.time()-t)
near=d<0.02
print('near',near.sum())
t=time.time(); w=winding_batch(V[near],CW,TW); print('wind near',time.time()-t, 'inside',(np.abs(w)>0.5).sum())
# local winding: faces within R of query -> approximate; test against full
from scipy.spatial import cKDTree
fc=CW[TW].mean(1); ft=cKDTree(fc)
Q=V[near]
t=time.time()
wl=np.zeros(len(Q))
for i,q in enumerate(Q):
    ids=ft.query_ball_point(q,0.03)
    if ids: wl[i]=winding_batch(q[None],CW,TW[ids])[0]
print('local',time.time()-t,'agree',np.mean((np.abs(wl)>0.5)==(np.abs(w)>0.5)))
