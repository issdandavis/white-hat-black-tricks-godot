import numpy as np, sys, time
sys.path.insert(0,'.')
from solve5 import ClosedField
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
t=time.time(); SPB=Samples(V,T,2); PB=SPB.points(V); print('samples',len(PB),time.time()-t)
t=time.time(); L=SkinLayer(V,T); print('layer',time.time()-t)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    t=time.time(); F=ClosedField(C,TC); print('closedfield',time.time()-t)
    t=time.time(); s,CP,dv=F.signed(PB); print('signed body samples vs',c,time.time()-t)
    SP=Samples(C,TC,3); P=SP.points(C)
    t=time.time(); L.signed(P,method='rim'); print('layer signed cloth samples',len(P),time.time()-t)
    t=time.time(); overlap_pairs(TriMesh(V,T),TriMesh(C,TC)); print('overlap',time.time()-t)
