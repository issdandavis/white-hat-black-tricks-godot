import numpy as np, sys, time
sys.path.insert(0,'.')
from solve5 import ClosedField
from solve2 import Samples
from fastlayer import winding_batch
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
PB=Samples(V,T,2).points(V)
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
F=ClosedField(C,TC)
t=time.time(); d,CP,fi,reg=F.mesh.closest(PB); print('closest',time.time()-t)
near=d<0.02; print('near',near.sum())
t=time.time(); w=winding_batch(PB[near],F.VW,F.TW); print('wind',time.time()-t)
