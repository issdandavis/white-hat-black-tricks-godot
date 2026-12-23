import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from fastsolve import adjacency_w
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
key=np.round(C,6); u,inv=np.unique(key,axis=0,return_inverse=True); CW=np.zeros((inv.max()+1,3)); CW[inv]=C; TW=inv[TC]
nw=len(CW)
E=adjacency_w(TW)
print('E',E.shape, 'edges lens mm', np.percentile(np.linalg.norm(CW[E[:,0]]-CW[E[:,1]],axis=1)*1000,[5,50,95]).round(1))
A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(nw,nw))
print('components',connected_components(A,directed=False)[0])
SP=Samples(C,TC,3)
P=SP.points(C); s=L.signed(P,method='rim')[0]
bad=np.where(s<0.001)[0]
seeds=np.unique(inv[TC[SP.ti[bad]].ravel()])
print('seeds',len(seeds))
# euclidean clustering of seed positions
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components as cc
pts=CW[seeds]
tr=cKDTree(pts); prs=list(tr.query_pairs(0.03))
M=coo_matrix((np.ones(len(prs)),([p[0] for p in prs],[p[1] for p in prs])),shape=(len(seeds),len(seeds)))
n,lab=cc(M,directed=False)
print('clusters',n)
for k in range(n):
    m=lab==k
    print(' cluster',k,'seeds',m.sum(),'centroid',pts[m].mean(0).round(3),'bbox',pts[m].min(0).round(3),pts[m].max(0).round(3))
np.save('data/dbg_v81_clusters.npy',dict(seeds=seeds,lab=lab,inv=inv),allow_pickle=True)
