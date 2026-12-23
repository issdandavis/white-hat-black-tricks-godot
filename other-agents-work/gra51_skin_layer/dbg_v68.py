import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
for f in ['data/snapcopy_v13_2226.npz','data/snapcopy_v11_2216.npz']:
  Z=np.load(f); c='Jules_Hoodie'
  C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
  SP=Samples(C1,TC,3)
  P1=SP.points(C1); s1=L.signed(P1,method='rim')[0]
  P0=SP.points(C0); s0,CP0,fi0,N0,d0=L.signed(P0,method='rim')
  deep=np.where(s0<-0.006)[0]
  ex=CP0[deep]-P0[deep]; exn=ex/np.linalg.norm(ex,axis=1,keepdims=True)
  mv=P1[deep]-P0[deep]
  prog=np.einsum('ij,ij->i',mv,exn)
  need=-s0[deep]+0.001
  print(f,'orig deep(>6mm) samples',len(deep))
  print('  progress along original exit / needed: pct',np.percentile(prog/need,[5,25,50,75,95]).round(2))
  print('  depth orig median %.2f now median %.2f; now still >6mm: %d'%(-np.median(s0[deep])*1000,-np.median(s1[deep])*1000,(s1[deep]<-0.006).sum()))
  print('  |move| median %.1f mm, tangential part median %.1f'%(np.median(np.linalg.norm(mv,axis=1))*1000, np.median(np.linalg.norm(mv-prog[:,None]*exn,axis=1))*1000))
  # thickness change: pair outer/inner
