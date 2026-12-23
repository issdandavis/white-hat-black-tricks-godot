import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from solve11 import pair_through_shell
for f in ['data/snapcopy_v13_b.npz','data/snapcopy_v11_b.npz']:
  Z=np.load(f); c='Jules_Hoodie'
  C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
  # position-based weld on original
  key0=np.round(C0,6); u0,inv0=np.unique(key0,axis=0,return_inverse=True)
  key1=np.round(C1,6)
  # welded positions
  CW0=np.zeros((inv0.max()+1,3)); CW0[inv0]=C0
  CW1=np.zeros_like(CW0); CW1[inv0]=C1
  TW=inv0[TC]
  pr=pair_through_shell(CW0,TW)
  m=pr!=np.arange(len(pr))
  th0=np.linalg.norm(CW0[m]-CW0[pr[m]],axis=1)*1000
  th1=np.linalg.norm(CW1[m]-CW1[pr[m]],axis=1)*1000
  mv=np.linalg.norm(CW1-CW0,axis=1)*1000
  near=((mv>1)|(mv[pr]>1))[m]
  print(f,'paired',m.sum(),'thickness orig pct',np.percentile(th0,[5,50,95]).round(2))
  print('  thickness now all pct',np.percentile(th1,[1,5,50,95,99]).round(2))
  print('  thickness now moved pct',np.percentile(th1[near],[1,5,50,95,99]).round(2),'n',near.sum())
  r=th1/np.maximum(th0,1e-6)
  print('  ratio moved pct',np.percentile(r[near],[1,5,25,50,75,95,99]).round(2))
  print('  moved welded verts',(mv>0.5).sum(),'move pct',np.percentile(mv,[50,90,99,100]).round(1))
