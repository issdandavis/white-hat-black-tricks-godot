import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from clothside import cloth_sides
from skinclip import weld
for who,act,fr,cloths in [('jules','idle',55,['Jules_Hoodie','Jules_Jeans']),('mara','idle',65,['Mara_Top','Mara_Pants','Mara_Apron']),('mara','walk',29,['Mara_Apron'])]:
  W=who.capitalize(); D=np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
  fi=int(np.argmin(np.abs(D['frames|'+act]-fr)))
  V=D[f'{W}_Body|'+act][fi].astype(float); T=D[f'{W}_Body|tris']
  L=SkinLayer(V,T); body=TriMesh(V,T)
  for c in cloths:
    tag=f'{who}_{act}_{fr}_{c}'
    S=np.load(f'/workspace/gra51_skin_layer/data/solved_g1_{tag}.npz'); TC=S['TC']
    for nm,C in (('before',S['C0']),('g1',S['C'])):
      C=C.astype(float)
      side,dot,inv,CW=cloth_sides(C,TC,L)
      wall=np.abs(dot)<0.5
      # adjacency between cloth tris via welded edges
      TW=inv[TC]
      emap={}
      for t,tri in enumerate(TW):
        for k in range(3):
          e=tuple(sorted((tri[k],tri[(k+1)%3]))); emap.setdefault(e,[]).append(t)
      nb={}
      for e,ts in emap.items():
        for t in ts:
          nb.setdefault(t,set()).update(x for x in ts if x!=t)
      # distance in rings from wall
      dist=np.full(len(TC),99); frontier=np.where(wall)[0]; dist[frontier]=0
      for r in range(1,6):
        nxt=[]
        for t in frontier:
          for u in nb.get(t,()):
            if dist[u]>r: dist[u]=r; nxt.append(u)
        frontier=nxt
      a,b=overlap_pairs(body,TriMesh(C,TC))
      ub=np.unique(b)
      dd=np.bincount(np.minimum(dist[ub],6),minlength=7)
      print(tag,nm,'overlap pairs',len(a),'cloth tris',len(ub),'wall tris',int(wall.sum()),'| ring-distance of overlap cloth tris to nearest wall tri',dd.tolist())
