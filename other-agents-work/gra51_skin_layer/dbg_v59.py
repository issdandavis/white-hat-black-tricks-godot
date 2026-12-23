import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
for c in ['Jules_Hoodie','Jules_Jeans']:
  C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
  inv,CW,TW=weld(C,TC)
  # connected components of welded mesh
  from scipy.sparse import coo_matrix
  from scipy.sparse.csgraph import connected_components
  e=np.concatenate([TW[:,[0,1]],TW[:,[1,2]],TW[:,[2,0]]])
  A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(CW),len(CW)))
  n,lab=connected_components(A,directed=False)
  print(c,'verts',len(C),'welded',len(CW),'tris',len(TC),'components',n, np.bincount(lab))
  L=SkinLayer(CW,TW)
  # thickness: for outer verts, distance to ...
  cen=CW.mean(0)
  print(' bbox',CW.min(0).round(3),CW.max(0).round(3))
  # edge length stats
  el=np.linalg.norm(CW[e[:,0]]-CW[e[:,1]],axis=1)
  print(' edge mm pct',np.percentile(el*1000,[5,50,95,100]).round(1))
