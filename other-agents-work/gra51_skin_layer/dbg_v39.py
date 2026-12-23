import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer, winding_batch
from skinclip import weld
from solve5 import ClosedField
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    inv,CW,TWc=weld(C,TC)
    a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
    # body triangles involved, their component
    comp=L.lab[invB[T[:,0]]]
    print(c,'overlap pairs',len(a))
    for k in np.unique(comp[a]):
        m=comp[a]==k
        bt=np.unique(a[m]); ct=np.unique(b[m])
        pts=V[np.unique(T[bt])]
        print('  body comp',k,'pairs',m.sum(),'body tris',len(bt),'cloth tris',len(ct),'bbox mm',np.round(pts.min(0)*1000,1),np.round(pts.max(0)*1000,1))
        # cluster body tris by connectivity? simple: cluster by position
        cen=V[T[bt]].mean(1)
        from scipy.cluster.hierarchy import fcluster, linkage
        if len(cen)>1:
            cl=fcluster(linkage(cen,method='single'),t=0.02,criterion='distance')
        else: cl=[1]
        for cc in np.unique(cl):
            p=cen[cl==cc]
            print('     cluster',cc,'tris',len(p),'center mm',np.round(p.mean(0)*1000,1),'extent',np.round((p.max(0)-p.min(0))*1000,1))
