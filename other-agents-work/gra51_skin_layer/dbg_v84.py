import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from solve13 import weld_pos
from solve11 import pair_through_shell
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); body=TriMesh(V,T)
Z=np.load('data/snapcopy_v14_it1.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
print('same as orig', np.allclose(C0,C1), 'max move mm', np.linalg.norm(C1-C0,axis=1).max()*1000)
for ne in [2,3,4,6]:
    SP=Samples(C1,TC,ne)
    s1=L.signed(SP.points(C1),method='rim')[0]; s0=L.signed(SP.points(C0),method='rim')[0]
    print('n_edge',ne,'deepest orig %.2f now %.2f'%(-s0.min()*1000,-s1.min()*1000),'viol now',(s1<0.001-1e-5).sum(), 'new deep>5mm that were >-1mm orig:', int(((s1<-0.005)&(s0>-0.001)).sum()))
print('pairs',len(overlap_pairs(body,TriMesh(C1,TC))[0]))
sv=L.signed(C1,method='rim')[0]; print('vertex deepest %.2f'%(-sv.min()*1000))
inv,CW0=weld_pos(C0); CW1=np.zeros_like(CW0); CW1[inv]=C1
pr=pair_through_shell(CW0,inv[TC])
m=pr!=np.arange(len(pr))
th0=np.linalg.norm(CW0[m]-CW0[pr[m]],axis=1)*1000; th1=np.linalg.norm(CW1[m]-CW1[pr[m]],axis=1)*1000
mv=np.linalg.norm(CW1-CW0,axis=1)*1000
near=((mv>1)|(mv[pr]>1))[m]
print('thickness orig median %.2f; now moved pct'%np.median(th0),np.percentile(th1[near],[1,5,50,95,99]).round(2))
print('moved verts >1mm',(mv>1).sum(),'move pct',np.percentile(mv,[50,90,99,100]).round(1))
# edge stretch
e=np.concatenate([inv[TC][:,[0,1]],inv[TC][:,[1,2]],inv[TC][:,[2,0]]])
r=np.linalg.norm(CW1[e[:,0]]-CW1[e[:,1]],axis=1)/np.maximum(np.linalg.norm(CW0[e[:,0]]-CW0[e[:,1]],axis=1),1e-9)
print('edge stretch pct',np.percentile(r,[0.1,1,50,99,99.9,100]).round(2))
