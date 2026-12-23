import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
body=TriMesh(V,T)
c=sys.argv[1]
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TWc=weld(C,TC); nw=len(CW)
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); 
# welded vertex normals oriented outward of solid
NW=np.zeros((nw,3))
fw=inv[TC]
for k in range(3):
    np.add.at(NW,fw[:,k],fn)
cen=C[TC].mean(1)
wp=winding_batch(cen+1.5e-4*fn/np.linalg.norm(fn,axis=1,keepdims=True),CW,TWc)
sgn=np.where(np.abs(wp)>0.5,-1,1)
# orient vertex normal: compare with face orientation
NW/=np.linalg.norm(NW,axis=1,keepdims=True)+1e-12
# check orientation by winding at vertex + eps*NW
wv=winding_batch(CW+3e-4*NW,CW,TWc)
NW=NW*np.where(np.abs(wv)>0.5,-1,1)[:,None]
SP=Samples(C,TC,3)
P=SP.points(C)
s=L.signed(P,method='rim')[0]
# contact weights per welded vertex: from violating samples
viol=s<0.001
Wv=np.zeros(nw)
for k in range(3):
    np.maximum.at(Wv,inv[SP.vi[viol,k]],1.0)
E=adjacency_w(TWc); deg=np.bincount(E[:,0],minlength=nw).astype(float); deg[deg==0]=1
# smooth weights to spread
for it in range(int(sys.argv[2]) if len(sys.argv)>2 else 6):
    acc=np.zeros(nw); np.add.at(acc,E[:,0],Wv[E[:,1]])
    Wv=np.maximum(Wv,0.6*acc/deg)
Wv=np.clip(Wv,0,1)
print(c,'contact weight verts',(Wv>0.01).sum())
for amt in [0.002,0.004,0.006,0.008,0.010,0.014,0.018,0.024,0.030]:
    Cn=C + (-NW*amt*Wv[:,None])[inv]
    pr=len(overlap_pairs(body,TriMesh(Cn,TC))[0])
    Pn=SP.points(Cn); sn=L.signed(Pn,method='rim')[0]
    print('  inward %.0f mm: pairs %d viol %d deepest %.2f'%(-amt*1000*-1,pr,(sn<0.001).sum(),-sn.min()*1000),flush=True)
for amt in [0.004,0.008,0.014]:
    Cn=C + (NW*amt*Wv[:,None])[inv]
    pr=len(overlap_pairs(body,TriMesh(Cn,TC))[0])
    Pn=SP.points(Cn); sn=L.signed(Pn,method='rim')[0]
    print('  outward %.0f mm: pairs %d viol %d deepest %.2f'%(amt*1000,pr,(sn<0.001).sum(),-sn.min()*1000),flush=True)
