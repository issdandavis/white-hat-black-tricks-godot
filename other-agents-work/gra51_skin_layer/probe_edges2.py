import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs, _seg_tri
from skinclip import weld
exec(open('/workspace/gra51_skin_layer/probe_edges.py').read().split('for who,act')[0].split('from skinclip import weld, components_of')[1])

def body_edge_hits(V,T,MC):
    EB=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1),axis=0)
    P0=V[EB[:,0]];P1=V[EB[:,1]]
    mid=(P0+P1)/2; half=np.linalg.norm(P1-P0,axis=1)/2
    lst=MC.tree.query_ball_point(mid, half+MC.rad.max())
    ia=[];ib=[]
    for i,l in enumerate(lst): ia+=[i]*len(l); ib+=list(l)
    ia=np.array(ia);ib=np.array(ib)
    h=_seg_tri(P0[ia],P1[ia],MC.A[ib],MC.B[ib],MC.C[ib])
    return EB, ia[h], ib[h]

for who,act,fr,c,tag in [('jules','idle',55,'Jules_Jeans','jules_idle_55_Jules_Jeans'),('mara','walk',29,'Mara_Apron','mara_walk_29_Mara_Apron')]:
  W=who.capitalize(); D=np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
  fi=int(np.argmin(np.abs(D['frames|'+act]-fr)))
  V=D[f'{W}_Body|'+act][fi].astype(float); T=D[f'{W}_Body|tris']
  L=SkinLayer(V,T); body=TriMesh(V,T)
  S=np.load(f'/workspace/gra51_skin_layer/data/solved_g1_{tag}.npz'); TC=S['TC']
  bvw=L.bv
  for nm,C in (('before',S['C0'].astype(float)),('g1after',S['C'].astype(float))):
    MC=TriMesh(C,TC)
    EB,ea,cb=body_edge_hits(V,T,MC)
    e=EB[ea]
    rimedge=bvw[L.inv[e[:,0]]]&bvw[L.inv[e[:,1]]]
    comp=L.lab[L.inv[e[:,0]]]
    print(tag,nm,'body-edge/cloth-tri hits',len(ea),'unique body edges',len(np.unique(ea)),'rim edges among them',int(rimedge.sum()),'comps',np.bincount(comp).tolist())
    # are hit cloth tris near cloth boundary?
    invc,CW,TW=weld(C,TC)
    from fastlayer import boundary_info
    bvc,_=boundary_info(len(CW),TW)
    hc=np.unique(cb)
    near_cb=bvc[invc[TC[hc]]].any(1)
    print('    hit cloth tris',len(hc),'touching cloth boundary',int(near_cb.sum()), 'cloth boundary verts',int(bvc.sum()))
    pts=V[e].reshape(-1,3)
    print('    hit body edge bbox',pts.min(0).round(3),pts.max(0).round(3))
    # z histogram
    zc=V[e].mean(1)
    print('    z range',zc[:,2].min().round(3),zc[:,2].max().round(3))
