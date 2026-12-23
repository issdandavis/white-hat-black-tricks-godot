import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load('data/snapcopy_v13_b.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; TC=Z[c+'_TC']; OC=Z[c+'_origC']; OT=Z[c+'_origTC']
# original edge lengths
oe=np.concatenate([np.linalg.norm(OC[OT[:,a]]-OC[OT[:,(a+1)%3]],axis=1) for a in range(3)])*1000
print('orig triangle max-edge pct', np.percentile([max(np.linalg.norm(OC[t[a]]-OC[t[(a+1)%3]]) for a in range(3))*1000 for t in OT],[5,50,95]).round(1))
cen=C0[TC].mean(1)
P=Samples(C0,TC,3).points(C0); SP=Samples(C0,TC,3); s=L.signed(P,method='rim')[0]
deep=np.unique(SP.ti[s<-0.003])
me=np.array([max(np.linalg.norm(C0[TC[t][a]]-C0[TC[t][(a+1)%3]]) for a in range(3))*1000 for t in deep])
print('subdivided mesh: tris with samples >3mm inside originally:',len(deep),'max edge pct',np.percentile(me,[5,50,95]).round(1))
# are these triangles present in original mesh? compare centroids
ocen=OC[OT].mean(1)
tr=cKDTree(OC)
# check if deep tri vertices are original vertices
oset=set(map(tuple,np.round(OC,6)))
orig_v=np.array([all(tuple(np.round(C0[v],6)) in oset for v in TC[t]) for t in deep])
print('deep tris whose 3 corners are all original vertices:',orig_v.sum())
