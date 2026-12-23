import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from skinclip import weld, components_of
for who,act,fr,c,tag in [('jules','idle',55,'Jules_Jeans','jules_idle_55_Jules_Jeans'),('mara','walk',29,'Mara_Apron','mara_walk_29_Mara_Apron'),('mara','idle',65,'Mara_Apron','mara_idle_65_Mara_Apron')]:
  W=who.capitalize(); D=np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
  fi=int(np.argmin(np.abs(D['frames|'+act]-fr)))
  V=D[f'{W}_Body|'+act][fi].astype(float); T=D[f'{W}_Body|tris']
  L=SkinLayer(V,T); body=TriMesh(V,T)
  S=np.load(f'/workspace/gra51_skin_layer/data/solved_g1_{tag}.npz'); TC=S['TC']
  inv,CW,TW=weld(S['C0'].astype(float),TC)
  nc,lab=components_of(len(CW),TW)
  sizes=np.bincount(lab)
  print(c,act,'cloth welded comps',nc,'sizes',sorted(sizes.tolist(),reverse=True)[:12])
  for nm,C in (('before',S['C0'].astype(float)),('after',S['C'].astype(float))):
    C=C.astype(float)
    a,b=overlap_pairs(body,TriMesh(C,TC)); ct=np.unique(b)
    sw=L.signed(C,method='wind')[0]
    comp_of_tri=lab[inv[TC[:,0]]]
    print(' ',nm,'body overlap tris',len(ct),'pairs',len(a),'per cloth comp', np.bincount(comp_of_tri[ct],minlength=nc).tolist(), 'verts inside',int((sw<0).sum()))
    # cloth normal vs body outward at overlap
    if len(ct):
      cen=C[TC[ct]].mean(1)
      s,CP,fidx,N,d=L.signed(cen,method='wind')
      fn=np.cross(C[TC[ct][:,1]]-C[TC[ct][:,0]],C[TC[ct][:,2]]-C[TC[ct][:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
      dot=np.einsum('ij,ij->i',fn,N)
      print('    overlap cloth-tri centroid s mm pct',np.percentile(s*1000,[5,50,95]).round(2),' cloth normal·body outward: frac negative',round(float((dot<0).mean()),2))
      print('    centroid bbox',cen.min(0).round(3),cen.max(0).round(3))
