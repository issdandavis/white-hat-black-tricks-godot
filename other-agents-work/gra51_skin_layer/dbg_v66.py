import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
for k in np.unique(L.lab):
    fk=np.where(L.lab==k)[0]; vs=np.unique(T[fk])
    print('comp',k,'tris',len(fk),'bbox',V[vs].min(0).round(3),V[vs].max(0).round(3))
Z=np.load('data/snapcopy_v11_2216.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
SP=Samples(C1,TC,4)
P1=SP.points(C1); s1,CP,fi,N,d=L.signed(P1,method='rim')
P0=SP.points(C0); s0=L.signed(P0,method='rim')[0]
for th in [0.0,-0.003,-0.005]:
    new=(s1<th)&(s0>0.001)
    print('now < %.0f mm but orig > 1 mm outside: %d samples'%(-th*1000,new.sum()))
# displacement of samples
print('sample displacement mm pct', np.percentile(np.linalg.norm(P1-P0,axis=1)*1000,[50,90,99,100]).round(1))
mv=np.linalg.norm(C1-C0,axis=1)*1000
print('vert move pct',np.percentile(mv,[50,90,99,100]).round(1),'moved>1mm',(mv>1).sum(),'moved>10mm',(mv>10).sum())
# deepest new
new=np.where((s1<-0.003)&(s0>0.001))[0]
for j in new[np.argsort(s1[new])][:12]:
    print(' new deep %.2f orig %.2f pos'%(s1[j]*1000,s0[j]*1000),P1[j].round(3),'from',P0[j].round(3),'bodycomp',L.lab[fi[j]],'tri',SP.ti[j], 'move', np.round((P1[j]-P0[j])*1000,1))
