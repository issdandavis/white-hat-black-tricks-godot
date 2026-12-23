import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load('data/snapcopy_v14_it1.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
SP=Samples(C1,TC,6)
P1=SP.points(C1); s1,CP,fi,N,d=L.signed(P1,method='rim')
P0=SP.points(C0); s0=L.signed(P0,method='rim')[0]
idx=np.argsort(s1)
seen=[]
for j in idx:
    if s1[j]>-0.005: break
    if any(np.linalg.norm(P1[j]-q)<0.015 for q in seen): continue
    seen.append(P1[j])
    print('now %.2f orig %.2f'%(s1[j]*1000,s0[j]*1000),'pos',P1[j].round(3),'from',P0[j].round(3),'move',np.round((P1[j]-P0[j])*1000,1),'comp',L.lab[fi[j]],'tri',SP.ti[j])
