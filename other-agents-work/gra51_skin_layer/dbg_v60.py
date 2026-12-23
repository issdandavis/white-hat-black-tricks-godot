import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
D=np.load('data/jules_anim.npz')
for c in ['Jules_Hoodie','Jules_Jeans']:
  C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
  inv,CW,TW=weld(C,TC)
  e=np.concatenate([TW[:,[0,1]],TW[:,[1,2]],TW[:,[2,0]]])
  A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(CW),len(CW)))
  n,lab=connected_components(A,directed=False)
  big=np.argmax(np.bincount(lab))
  idx=np.where(lab==big)[0]
  P=CW[idx]
  # normals
  N=np.zeros_like(CW)
  fn=np.cross(CW[TW[:,1]]-CW[TW[:,0]],CW[TW[:,2]]-CW[TW[:,0]])
  for k in range(3): np.add.at(N,TW[:,k],fn)
  N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-15
  from scipy.spatial import cKDTree
  tr=cKDTree(P)
  d,j=tr.query(P,k=12)
  res=[]
  for a in range(len(P)):
    na=N[idx[a]]
    best=None
    for kk in range(1,12):
      b=j[a,kk]; v=P[b]-P[a]; dist=np.linalg.norm(v)
      if dist<1e-9 or dist>0.008: continue
      if (v@na)/dist < -0.7 and N[idx[b]]@na < -0.5:
        best=dist;break
    res.append(best if best is not None else np.nan)
  res=np.array(res)
  print(c,'paired',np.isfinite(res).mean().round(3),'thickness mm pct',np.nanpercentile(res*1000,[5,50,95]).round(2))
