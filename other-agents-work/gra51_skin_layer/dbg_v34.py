import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer, winding_batch
from skinclip import weld
from solve5 import ClosedField
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
for c in ['Jules_Hoodie','Jules_Jeans','Jules_Backpack']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    inv,CW,TWc=weld(C,TC)
    nc=len(TWc)
    # boundary edges?
    from fastlayer import boundary_info
    bv,be=boundary_info(len(CW),TWc)
    print(c,'tris',nc,'boundary edges',len(be))
    w=winding_batch(V,CW,TWc)
    comp=L.lab[invB]
    for k in [0,1,2]:
        m=(np.abs(w)>0.5)&(comp==k)
        print('   body comp',k,'verts inside garment volume',m.sum())
