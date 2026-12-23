import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from skinclip import weld, components_of

def seg_hits(P0,P1,M):
    """count mesh triangles pierced by each segment"""
    mid=(P0+P1)/2; half=np.linalg.norm(P1-P0,axis=1)/2
    lst=M.tree.query_ball_point(mid, half+M.rad.max())
    out=np.zeros(len(P0),int)
    ia=[];ib=[]
    for i,l in enumerate(lst):
        ia+= [i]*len(l); ib+=list(l)
    if not ia: return out
    ia=np.array(ia); ib=np.array(ib)
    from fastgeom import _seg_tri
    h=_seg_tri(P0[ia],P1[ia],M.A[ib],M.B[ib],M.C[ib])
    np.add.at(out,ia,h.astype(int))
    return out

for who,act,fr,c,tag in [('jules','idle',55,'Jules_Jeans','jules_idle_55_Jules_Jeans'),('mara','walk',29,'Mara_Apron','mara_walk_29_Mara_Apron'),('jules','idle',55,'Jules_Hoodie','jules_idle_55_Jules_Hoodie'),('mara','idle',65,'Mara_Top','mara_idle_65_Mara_Top')]:
  W=who.capitalize(); D=np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
  fi=int(np.argmin(np.abs(D['frames|'+act]-fr)))
  V=D[f'{W}_Body|'+act][fi].astype(float); T=D[f'{W}_Body|tris']
  L=SkinLayer(V,T); body=TriMesh(V,T)
  S=np.load(f'/workspace/gra51_skin_layer/data/solved_g1_{tag}.npz'); TC=S['TC']
  # body boundary loops
  print(tag, 'body rim verts', int(L.bv.sum()), 'body comps', len(L.comps))
  for nm,C in (('before',S['C0'].astype(float)),('g1after',S['C'].astype(float))):
    a,b=overlap_pairs(body,TriMesh(C,TC)); ct=np.unique(b)
    E=np.unique(np.sort(np.vstack([TC[:,[0,1]],TC[:,[1,2]],TC[:,[2,0]]]),axis=1),axis=0)
    h=seg_hits(C[E[:,0]],C[E[:,1]],body)
    sw=L.signed(C,method='wind')[0]
    print('  ',nm,'overlap cloth tris',len(ct),'pairs',len(a),'| cloth edges piercing body',int((h>0).sum()),'| cloth verts inside(wind)',int((sw<0).sum()))
    # body edges piercing cloth
    MC=TriMesh(C,TC)
    EB=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1),axis=0)
    hb=seg_hits(V[EB[:,0]],V[EB[:,1]],MC)
    print('     body edges piercing cloth',int((hb>0).sum()))
