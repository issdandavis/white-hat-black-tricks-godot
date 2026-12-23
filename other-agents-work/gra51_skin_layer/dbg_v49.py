import numpy as np, sys
sys.path.insert(0,'.')
import solve10
from solve10 import solve10
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
L=SkinLayer(V,T)
Cs,hist,res=solve10(V,T,{'Jules_Hoodie':(C,TC)},gap=0.001,max_iter=1,verbose=True)
C1=Cs['Jules_Hoodie']
SP=Samples(C,TC,3)
P0=SP.points(C); s0=L.signed(P0,method='rim')[0]
P1=SP.points(C1); s1=L.signed(P1,method='rim')[0]
mv=C1-C
print('moved verts',(np.linalg.norm(mv,axis=1)>1e-7).sum(),'max move',np.linalg.norm(mv,axis=1).max()*1000)
ins=s0<0
print('inside before',ins.sum(),'after',(s1<0).sum())
print('deepest before',-s0.min()*1000,'same sample after',-s1[np.argmin(s0)]*1000, 'deepest after',-s1.min()*1000)
prog=s1-s0
print('inside samples: s change mm pct',np.percentile(prog[ins]*1000,[10,50,90]).round(3))
np.savez('data/dbg_v49.npz',C=C,C1=C1,TC=TC)
