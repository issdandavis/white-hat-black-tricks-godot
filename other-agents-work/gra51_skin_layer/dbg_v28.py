import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer, winding_batch
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
for k in range(len(L.comps)):
    print('comp',k,'tris',len(L.comps[k]))
# torso = comp 1
torso=L.comps[1]
for k in [0,2]:
    hv=VW[L.lab==k]
    w=winding_batch(hv,VW,torso)
    ins=np.abs(w)>0.5
    print('hand',k,'verts inside torso',ins.sum(),'of',len(hv))
    if ins.sum():
        print('   bbox mm',np.round(hv[ins].min(0)*1000,1),np.round(hv[ins].max(0)*1000,1))
# cloth verts inside torso
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float)
    w=winding_batch(C,VW,torso)
    print(c,'verts inside torso',(np.abs(w)>0.5).sum(),'of',len(C))
