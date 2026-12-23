import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from solve13 import weld_pos
from solve11 import pair_through_shell
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load('data/snapcopy_v15_it1.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
SP=Samples(C1,TC,6)
P1=SP.points(C1); s1,CP,fi,N,d=L.signed(P1,method='rim')
P0=SP.points(C0); s0=L.signed(P0,method='rim')[0]
seen=[]
for j in np.argsort(s1):
    if s1[j]>-0.004: break
    if any(np.linalg.norm(P1[j]-q)<0.015 for q in seen): continue
    seen.append(P1[j])
    print('now %.2f orig %.2f'%(s1[j]*1000,s0[j]*1000),'pos',P1[j].round(3),'move',np.round((P1[j]-P0[j])*1000,1),'comp',L.lab[fi[j]])
new=(s1<-0.003)&(s0>-0.001)
print('new deep >3mm:',new.sum(),'of',(s1<-0.003).sum())
inv,CW0=weld_pos(C0); CW1=np.zeros_like(CW0); CW1[inv]=C1
pr=pair_through_shell(CW0,inv[TC]); m=pr!=np.arange(len(pr))
th0=np.linalg.norm(CW0[m]-CW0[pr[m]],axis=1)*1000; th1=np.linalg.norm(CW1[m]-CW1[pr[m]],axis=1)*1000
thin=np.where(m)[0][th1<2.5]
print('pairs with thickness < 2.5 mm:',len(thin))
for a in thin[:20]:
    print('  thin %.2f -> %.2f at'%(th0[th1<2.5][list(thin).index(a)],th1[th1<2.5][list(thin).index(a)]),CW1[a].round(3), 'move', np.round((CW1[a]-CW0[a])*1000,1))
