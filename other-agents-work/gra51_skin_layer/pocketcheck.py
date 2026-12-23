"""pocketcheck: are hand vertices near the hoodie inside the hoodie solid / inside the hoodie cavity?"""
import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import winding_batch, SkinLayer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
n=len(V)
rows=np.concatenate([T[:,0],T[:,1],T[:,2]]); cols=np.concatenate([T[:,1],T[:,2],T[:,0]])
nc,lab=connected_components(coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n)),directed=False)
print('body comps', [(int(c), int((lab==c).sum()), np.round(V[lab==c].mean(0),3).tolist()) for c in range(nc)])
# cloth signed: use SkinLayer on cloth
LC=SkinLayer(C,TC)
for comp in (3,5):
    m=lab==comp
    P=V[m]
    sel=P[:,2]<1.10
    P=P[sel]
    s=LC.signed(P,method='rim')[0]
    print('comp',comp,'verts z<1.10',len(P),'inside cloth solid (s<0)',int((s<0).sum()))
    # classify: inside solid vs cavity: winding of outer? just report z bands of inside verts
    ins=P[s<0]
    if len(ins): print('   inside solid bbox', np.round(ins.min(0),3), np.round(ins.max(0),3))
