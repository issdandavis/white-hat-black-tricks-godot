import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from solve2 import Samples
from fastsolve import outward_dirs
D=np.load('/workspace/gra51_skin_layer/data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C0=D['Jules_Jeans|idle'][54].astype(float); TC=D['Jules_Jeans|tris']
SP=Samples(C0,TC,3)
P=SP.points(C0)
s,CP,fi,N,d=L.signed(P,method='rim')
i=int(np.argmin(s))
t=SP.ti[i]
print('deepest sample',np.round(P[i],4),'s mm',s[i]*1000,'tri',t,'bary',SP.bw[i])
vids=TC[t]
print('tri verts',vids, np.round(C0[vids],4).tolist())
sv=L.signed(C0[vids],method='rim')[0]; print('vert s mm',np.round(sv*1000,2))
# samples of this triangle
m=SP.ti==t
ss=L.signed(P[m],method='rim')[0]
print('tri samples s mm',np.round(ss*1000,1).tolist())
print('tri edges mm', np.round(np.linalg.norm(C0[vids]-C0[np.roll(vids,-1)],axis=1)*1000,1))
# other triangles sharing these verts
for v in vids:
    ts=np.where((TC==v).any(1))[0]
    print(' vert',v,'adjacent tris',len(ts))
