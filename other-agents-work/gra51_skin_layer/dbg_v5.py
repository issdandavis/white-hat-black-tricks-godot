import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C0=D['Jules_Jeans|idle'][54].astype(float); TC=D['Jules_Jeans|tris']
SP=Samples(C0,TC,3)
S=np.load('data/dbg_v3_snaps.npz')
for k in ['0','40']:
    C=S[k]; P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
    t=92
    m=SP.ti==t
    print('snap',k,'tri92 samples s mm',np.round(s[m]*1000,2).tolist())
    print('   bary',SP.bw[m].round(2).tolist())
    tri=TC[t]; print('   verts',tri,'pos',C[tri].round(4).tolist())
    cen=C[tri].mean(0)
    # body faces near centroid
    dd,ccp,ffi,_=TriMesh(V,T).closest(cen[None])
    print('   centroid closest body dist mm',dd*1000, 'body face', ffi)
    # overlap pairs involving tri 92
    a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
    print('   pairs total',len(a),'pairs with tri92',int((b==t).sum()))
    deep=np.argsort(s)[:20]
    print('   deepest 20 s', np.round(s[deep]*1000,2).tolist(),'tris',SP.ti[deep].tolist())
# triangle sizes
e=np.linalg.norm(C0[TC[:,1]]-C0[TC[:,0]],axis=1)
print('edge len mm pct',np.percentile(e*1000,[50,90,99,100]))
