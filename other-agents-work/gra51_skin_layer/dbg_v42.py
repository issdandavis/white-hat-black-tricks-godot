import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
body=TriMesh(V,T)
c=sys.argv[1]
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TWc=weld(C,TC); nw=len(CW)
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]])
NW=np.zeros((nw,3)); fw=inv[TC]
for k in range(3): np.add.at(NW,fw[:,k],fn)
NW/=np.linalg.norm(NW,axis=1,keepdims=True)+1e-12
wv=winding_batch(CW+1e-4*NW,CW,TWc)
NW=NW*np.where(np.abs(wv)>0.5,-1,1)[:,None]
SP=Samples(C,TC,3); P=SP.points(C)
s=L.signed(P,method='rim')[0]
ins=P[s<0.0]
tree=cKDTree(ins)
d,j=tree.query(CW)
R=float(sys.argv[2]) if len(sys.argv)>2 else 0.02
Wt=np.clip(1-d/R,0,1); Wt=Wt*Wt*(3-2*Wt)
print(c,'verts in region',(Wt>0).sum(),'R',R)
for amt in [-0.030,-0.024,-0.018,-0.014,-0.010,-0.006,-0.003,0.003,0.006,0.010,0.014,0.018,0.024,0.030]:
    # negative amt = inward (-NW)
    Cn=C+(NW*(amt*Wt)[:,None])[inv]
    pr=len(overlap_pairs(body,TriMesh(Cn,TC))[0])
    sn=L.signed(SP.points(Cn),method='rim')[0]
    print('  move %+.0f mm along outward normal: pairs %d viol<1mm %d deepest %.2f'%(amt*1000,pr,(sn<0.001).sum(),-sn.min()*1000),flush=True)
