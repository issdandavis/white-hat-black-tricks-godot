import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C0=D['Jules_Jeans|idle'][54].astype(float); TC=D['Jules_Jeans|tris']
inv,CW,TW=weld(C0,TC)
print('cloth verts',len(C0),'welded',len(CW))
# components
from skinclip import components_of
nc,lab=components_of(len(CW),TW); print('components',nc, np.bincount(lab)[:10])
S=np.load('data/dbg_v3_snaps.npz')
C=S['0']
for t in [92]:
    tri=TC[t]; pts=C[tri]
    n=np.cross(pts[1]-pts[0],pts[2]-pts[0]); n/=np.linalg.norm(n)
    cen=pts.mean(0)
    print('tri normal',n.round(3))
    s,CP,fi,N,d=L.signed(cen[None],method='rim')
    print('centroid s',s*1000,'CP-cen',(CP[0]-cen).round(4),'N',N[0].round(3))
    # cast ray from centroid along +- normal, find intersections with body? use closest
# signed distance of ALL cloth verts
s=L.signed(C,method='rim')[0]
print('cloth vert s mm pct',np.percentile(s*1000,[0,1,5,50]))
# For tri 92, look at neighbourhood: find body points near centroid and see if centroid is between legs
cen=C[TC[92]].mean(0)
tr=cKD=None
from scipy.spatial import cKDTree
bt=cKDTree(V)
dd,ii=bt.query(cen,k=12)
print('nearest body verts dist mm',(dd*1000).round(2),'x', V[ii,0].round(3))
print('centroid',cen.round(4))
# body x extent near this height
m=(np.abs(V[:,2]-cen[2])<0.01)
print('body x range at z~cen', V[m,0].min().round(3), V[m,0].max().round(3), 'y',V[m,1].min().round(3),V[m,1].max().round(3))
# which side: jeans verts near centroid
ct=cKDTree(C); dd,ii=ct.query(cen,k=8); print('near cloth verts', (dd*1000).round(1), C[ii].round(4).tolist())
