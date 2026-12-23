import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
print('body comps', np.unique(L.lab).tolist() if hasattr(L,'lab') else '')
for f,c in [('data/snapcopy_v11_2216.npz','Jules_Hoodie'),('data/snapcopy_v13_2217.npz','Jules_Hoodie')]:
    Z=np.load(f); C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
    SP=Samples(C1,TC,4)
    P=SP.points(C1); s,CP,fi,N,d=L.signed(P,method='rim')
    P0=SP.points(C0); s0=L.signed(P0,method='rim')[0]
    print(f,'tris',len(TC),'deepest orig %.2f now %.2f'%(-s0.min()*1000,-s.min()*1000))
    order=np.argsort(s)[:400]
    # cluster deep samples spatially
    deep=np.where(s<-0.005)[0]
    print(' samples deeper than 5mm:',len(deep),' deeper than 7mm:',(s<-0.007).sum())
    pts=P[deep]
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    if len(deep):
        tr=cKDTree(pts); pairs=tr.query_pairs(0.012)
        A=coo_matrix((np.ones(len(pairs)),([p[0] for p in pairs],[p[1] for p in pairs])),shape=(len(pts),len(pts)))
        n,lab=connected_components(A,directed=False)
        for k in range(n):
            m=lab==k
            j=deep[m]
            jj=j[np.argmin(s[j])]
            bodycomp = L.lab[fi[jj]] if hasattr(L,'lab') and fi[jj]>=0 else -1
            mv=np.linalg.norm(C1-C0,axis=1)[TC[SP.ti[jj]]].max()*1000
            print('  cluster',k,'n',m.sum(),'deepest %.2f (orig there %.2f)'%(-s[jj]*1000,-s0[jj]*1000),'pos',P[jj].round(3),'closest body',CP[jj].round(3),'bodycomp',bodycomp,'exit dir',np.round((CP[jj]-P[jj])/max(np.linalg.norm(CP[jj]-P[jj]),1e-9),2),'corner move max %.1f'%mv, 'tri', SP.ti[jj])
