import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
for f in ['data/snapcopy_v13_b.npz','data/snapcopy_v11_b.npz']:
  Z=np.load(f); c='Jules_Hoodie'
  C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
  SP=Samples(C1,TC,4)
  P1=SP.points(C1); s1,CP,fi,N,d=L.signed(P1,method='rim')
  P0=SP.points(C0); s0=L.signed(P0,method='rim')[0]
  print(f,'deepest now %.2f'%(-s1.min()*1000))
  idx=np.argsort(s1)[:3000]
  idx=idx[s1[idx]<-0.005]
  # group by triangle
  tris=np.unique(SP.ti[idx])
  rows=[]
  for t in tris:
    j=idx[SP.ti[idx]==t]
    jj=j[np.argmin(s1[j])]
    rows.append((s1[jj],t,jj))
  rows.sort(key=lambda r:r[0])
  for s,t,jj in rows[:15]:
    print('  tri',t,'now %.2f orig %.2f'%(s*1000,s0[jj]*1000),'pos',P1[jj].round(3),'from',P0[jj].round(3),'move',np.round((P1[jj]-P0[jj])*1000,1),'bodycomp',L.lab[fi[jj]], 'corner z', C1[TC[t]][:,2].round(3))
  new=(s1<-0.005)&(s0>-0.001)
  print('  samples now >5mm deep that were not deep (<1mm) originally:',new.sum(),'of',(s1<-0.005).sum())
