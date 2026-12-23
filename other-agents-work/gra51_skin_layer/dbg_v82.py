import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from solve2 import Samples
from solve10 import sphere
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); body=TriMesh(V,T)
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
key=np.round(C,6); u,inv=np.unique(key,axis=0,return_inverse=True); CW=np.zeros((inv.max()+1,3)); CW[inv]=C
K=np.load('data/dbg_v81_clusters.npy',allow_pickle=True).item()
seeds,lab=K['seeds'],K['lab']
SP=Samples(C,TC,3)
def stats(Cx):
    p=len(overlap_pairs(body,TriMesh(Cx,TC))[0]); ss=L.signed(SP.points(Cx),method='rim')[0]
    return p,int((ss<0.001-1e-5).sum()),round(-ss.min()*1000,2),round(np.linalg.norm(Cx-C,axis=1).max()*1000,1)
print('base',stats(C),flush=True)
dirs=np.vstack([sphere(40)])
# euclidean distance weights from cluster seeds
for k in range(lab.max()+1):
    sd=CW[seeds[lab==k]]
    dist=cKDTree(sd).query(CW)[0]
    for R in [0.04,0.07]:
        w=np.clip(1-dist/R,0,1); w=w*w*(3-2*w)
        res=[]
        for dvec in dirs:
            for dm in [5,10,15,20,30,40]:
                Cn=C+(w[:,None]*dvec*dm/1000)[inv]
                st=stats(Cn)
                res.append((st[0]+st[1],)+st+(dm,)+tuple(np.round(dvec,2)))
        res.sort()
        print('cluster',k,'R',R,'top',res[:4],flush=True)
