import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from clothside import cloth_sides
for who,act,fr,cloths in [('jules','idle',55,['Jules_Hoodie','Jules_Jeans']),('mara','idle',65,['Mara_Top','Mara_Pants','Mara_Apron']),('mara','walk',29,['Mara_Apron'])]:
  W=who.capitalize(); D=np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
  fi=int(np.argmin(np.abs(D['frames|'+act]-fr)))
  V=D[f'{W}_Body|'+act][fi].astype(float); T=D[f'{W}_Body|tris']
  L=SkinLayer(V,T); body=TriMesh(V,T)
  for c in cloths:
    tag=f'{who}_{act}_{fr}_{c}'
    S=np.load(f'/workspace/gra51_skin_layer/data/solved_g1_{tag}.npz'); TC=S['TC']
    out=[]
    for nm,C in (('before',S['C0']),('g1',S['C'])):
      C=C.astype(float)
      side,dot,inv,CW=cloth_sides(C,TC,L)
      a,b=overlap_pairs(body,TriMesh(C,TC))
      cnt=[int((side[b]==k).sum()) for k in (1,-1,0)]
      a2,b2=overlap_pairs(L.mesh,TriMesh(C,TC))
      cnt2=[int((side[b2]==k).sum()) for k in (1,-1,0)]
      # outer verts inside
      sw=L.signed(C,method='wind')[0]
      out.append(f'{nm}: body pairs {len(a)} (outer/inner/rim {cnt}) shell pairs {len(a2)} ({cnt2}); side counts all tris {[int((side==k).sum()) for k in (1,-1,0)]}')
    print(tag); [print('   ',o) for o in out]
