import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); body=TriMesh(V,T)
for f in sys.argv[1:]:
    Z=np.load(f); c='Jules_Hoodie'
    C=Z[c+'_C']; TC=Z[c+'_TC']; C0=Z[c+'_C0'] if Z[c+'_C0'].shape==Z[c+'_C'].shape else Z[c+'_origC'] if c+'_origC' in Z.files else Z[c+'_C']
    p=len(overlap_pairs(body,TriMesh(C,TC))[0])
    out=[f,'pairs',p]
    for ne in [2,3,4,6]:
        SP=Samples(C,TC,ne); s=L.signed(SP.points(C),method='rim')[0]
        out.append('n%d deepest %.2f viol %d'%(ne,-s.min()*1000,(s<0.001-1e-5).sum()))
    sv=L.signed(C,method='rim')[0]
    out.append('verts deepest %.2f'%(-sv.min()*1000))
    out.append('maxmove %.1f'%(np.linalg.norm(C-C0,axis=1).max()*1000))
    print(*out)
