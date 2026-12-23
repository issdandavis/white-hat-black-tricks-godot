import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer
from skinclip import weld
from fastsolve import adjacency_w, smooth_welded
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); vl=L.lab[L.inv]
inv,VW,TW=weld(V,T); E=adjacency_w(TW)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    F=ClosedField(C,TC); s,CP,dv=F.signed(V)
    near=(s<0.004)
    for comp in [0,1,2]:
        m=near&(vl==comp)
        print(c,'comp',comp,'verts within 4mm of cloth',int(m.sum()),'inside',int(((s<0)&(vl==comp)).sum()))
    # hand mesh spacing
    for comp in [0,2]:
        ids=np.where(vl==comp)[0]
        ee=E[np.isin(E[:,0],inv[ids])]
        ln=np.linalg.norm(VW[ee[:,0]]-VW[ee[:,1]],axis=1)
        print('  hand comp',comp,'edge mm median',round(np.median(ln)*1000,2))
