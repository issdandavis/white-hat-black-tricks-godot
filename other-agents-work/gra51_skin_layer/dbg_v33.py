import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
torso=L.comps[1]
from fastgeom import TriMesh
MT=TriMesh(VW,torso)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    SP=Samples(C,TC,3); P=SP.points(C)
    s,CP,fi,N,d=L.signed(P,method='rim')
    ins=s<0
    dt=MT.closest(P[ins])[0]
    print(c,'cloth samples inside hands',ins.sum(),'distance to torso surface mm pct',np.round(np.percentile(dt,[0,10,50,90])*1000,1))
    # torso winding of these samples
    w=winding_batch(P[ins],VW,torso)
    print('   inside torso',(np.abs(w)>0.5).sum())
    # all cloth samples distance to torso
    dall=MT.closest(P)[0]
    print('   all cloth samples dist to torso pct mm',np.round(np.percentile(dall,[1,5,50])*1000,1))
