import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.spatial import cKDTree
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
for c in ['Jules_Hoodie','Jules_Jeans']:
  C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
  inv,CW,TW=weld(C,TC)
  LC=SkinLayer(CW,TW)
  s=LC.signed(V,method='rim')[0]
  inside=s<0
  print(c,'hand/body verts inside cloth solid',inside.sum(),'depth mm',np.round(-np.sort(s[inside])[:20]*1000,1))
  # components of body
  from scipy.sparse import coo_matrix
  from scipy.sparse.csgraph import connected_components
  e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]])
  A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),len(V)))
  n,lab=connected_components(A,directed=False)
  for k in range(n):
    m=(lab==k)&inside
    if m.any(): print('  comp',k,'inside',m.sum(),'z',V[lab==k][:,2].min().round(2),V[lab==k][:,2].max().round(2))
  # for cloth samples inside body: signed distance of that point... 
  LB=SkinLayer(V,T); SP=Samples(C,TC,3); P=SP.points(C); sb=LB.signed(P,method='rim')[0]
  ins=sb<0
  # are these samples inside the cloth solid? trivially on surface. classify which side of shell: use cloth normal
  print('  cloth samples inside body',ins.sum(),'deepest',round(-sb.min()*1000,2))
