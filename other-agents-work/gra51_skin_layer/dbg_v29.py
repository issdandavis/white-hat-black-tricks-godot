import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer, winding_batch
from skinclip import weld
from solve5 import ClosedField
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    FC=ClosedField(C,TC)
    sb=FC.signed(V)[0]
    comp=L.lab[invB]
    tree=cKDTree(V)
    for k in [0,2]:
        m=(sb<0)&(comp==k)
        if not m.any(): continue
        pts=V[m]
        # cluster
        from scipy.cluster.hierarchy import fcluster, linkage
        if len(pts)>1:
            cl=fcluster(linkage(pts,method='single'),t=0.015,criterion='distance')
        else: cl=np.ones(len(pts))
        print(c,'hand',k,'inside cloth verts',m.sum(),'clusters',len(np.unique(cl)))
        for cc in np.unique(cl):
            p=pts[cl==cc]
            print('    cluster',cc,'n',len(p),'center mm',np.round(p.mean(0)*1000,1),'extent mm',np.round((p.max(0)-p.min(0))*1000,1))
