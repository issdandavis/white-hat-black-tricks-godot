import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from solve2 import Samples
from fastsolve import adjacency_w
from solve10 import sphere
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); body=TriMesh(V,T)
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
key=np.round(C,6); u,inv=np.unique(key,axis=0,return_inverse=True); CW=np.zeros((inv.max()+1,3)); CW[inv]=C; TW=inv[TC]
nw=len(CW)
E=adjacency_w(TW)
el=np.linalg.norm(CW[E[:,0]]-CW[E[:,1]],axis=1)
G=coo_matrix((el,(E[:,0],E[:,1])),shape=(nw,nw)).tocsr()
SP=Samples(C,TC,3)
P=SP.points(C); s=L.signed(P,method='rim')[0]
bad=np.where(s<0.001)[0]
seeds=np.unique(inv[TC[SP.ti[bad]].ravel()])
# clusters of seeds by geodesic distance
Dg=dijkstra(G,indices=seeds)
dss=Dg[:,seeds]
from scipy.sparse.csgraph import connected_components
Adj=(dss<0.025)
ncl,lab=connected_components(coo_matrix(Adj),directed=False)
print('seeds',len(seeds),'clusters',ncl,np.bincount(lab))
def stats(Cx):
    p=len(overlap_pairs(body,TriMesh(Cx,TC))[0]); ss=L.signed(SP.points(Cx),method='rim')[0]
    return p,int((ss<0.001-1e-5).sum()),round(-ss.min()*1000,2)
print('base',stats(C))
dirs=np.vstack([sphere(60),[[0,0,1],[0,0,-1]]])
base=stats(C)
results=[]
for k in range(ncl):
    sd=seeds[lab==k]
    dist=dijkstra(G,indices=sd).min(0)
    for R in [0.02,0.035,0.05]:
        w=np.clip(1-dist/R,0,1); w=w*w*(3-2*w)
        best=None
        for dvec in dirs:
            for dist_mm in [4,8,12,16,20,25,30]:
                Cn=C+(w[:,None]*dvec*dist_mm/1000)[inv]
                st=stats(Cn)
                score=st[0]+st[1]
                if best is None or score<best[0]: best=(score,)+st+(dist_mm,)+tuple(np.round(dvec,2))
        print('cluster',k,'R',R,'best',best,flush=True)
