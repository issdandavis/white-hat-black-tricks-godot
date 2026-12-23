import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
key=np.round(C,6); u,inv=np.unique(key,axis=0,return_inverse=True); CW=np.zeros((inv.max()+1,3)); CW[inv]=C; TW=inv[TC]
# outer/inner pairing
from solve11 import pair_through_shell
pr=pair_through_shell(CW,TW)
# Build surface sheets: connect vertices that are adjacent but NOT through-thickness pairs.
# classify faces as outer/inner? Use normal orientation vs garment center.
# Simpler: face adjacency across edges; through-thickness edges connect outer and inner via rim.
# Compute for each face whether it faces outward from garment axis.
cen=CW.mean(0)
fn=np.cross(CW[TW[:,1]]-CW[TW[:,0]],CW[TW[:,2]]-CW[TW[:,0]])
fc=CW[TW].mean(1)
# radial direction from vertical axis
rad=fc-cen; rad[:,2]=0
outward=np.einsum('ij,ij->i',fn,rad)>0
print('faces outward',outward.sum(),'inward',(~outward).sum())
SP=Samples(C,TC,3)
P=SP.points(C); s=L.signed(P,method='rim')[0]
deep=s<-0.004
ti=SP.ti[deep]
print('deep samples',deep.sum(),'on outward faces',outward[ti].sum(),'on inward faces',(~outward[ti]).sum())
# radial distance of deep samples from axis
for lab,m in [('out',outward[ti]),('in',~outward[ti])]:
    if m.any():
        pp=P[deep][m]
        print(lab,'sample positions bbox',pp.min(0).round(3),pp.max(0).round(3))
# pocket: look at horizontal slice? print z histogram of deep
print('deep z pct',np.percentile(P[deep][:,2],[0,25,50,75,100]).round(3))
