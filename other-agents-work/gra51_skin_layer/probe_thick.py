import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs, _seg_tri
from skinclip import weld, vertex_normals
for who,act,fr,cloths in [('jules','idle',55,['Jules_Hoodie','Jules_Jeans']),('mara','idle',65,['Mara_Top','Mara_Pants','Mara_Apron']),('mara','walk',29,['Mara_Apron'])]:
  W=who.capitalize(); D=np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
  fi=int(np.argmin(np.abs(D['frames|'+act]-fr)))
  V=D[f'{W}_Body|'+act][fi].astype(float); T=D[f'{W}_Body|tris']
  L=SkinLayer(V,T); body=TriMesh(V,T)
  for c in cloths:
    C=D[c+'|'+act][fi].astype(float); TC=D[c+'|tris']
    inv,CW,TW=weld(C,TC); NW=vertex_normals(CW,TW)
    # closed? volume sign
    vol=np.einsum('ij,ij->i',CW[TW[:,0]],np.cross(CW[TW[:,1]],CW[TW[:,2]])).sum()/6
    s=L.signed(CW,method='wind')[0]
    ndot=np.einsum('ij,ij->i',NW,L.signed(CW,method='wind')[3])
    # shoot ray from each welded vert inward along -normal, find nearest hit on same cloth -> thickness
    MC=TriMesh(C,TC)
    P0=CW-NW*1e-5; P1=CW-NW*0.05
    lst=MC.tree.query_ball_point(CW,0.05+MC.rad.max())
    th=np.full(len(CW),np.nan)
    for i,l in enumerate(lst):
        if not len(l): continue
        l=np.array(l)
        # param t of intersection
        A,B,Cc=MC.A[l],MC.B[l],MC.C[l]
        d=(P1[i]-P0[i]); e1=B-A; e2=Cc-A
        h=np.cross(d,e2); a=np.einsum('ij,ij->i',e1,h)
        ok=np.abs(a)>1e-14
        f=np.where(ok,1/np.where(ok,a,1),0)
        sv=P0[i]-A; u=f*np.einsum('ij,ij->i',sv,h); q=np.cross(sv,e1); v=f*(q@d); t=f*np.einsum('ij,ij->i',e2,q)
        hit=ok&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>1e-4)&(t<=1)
        if hit.any(): th[i]=t[hit].min()*0.05
    outer=ndot>0
    a,b=overlap_pairs(body,TriMesh(C,TC))
    print(c,act,fr,'welded',len(CW),'vol',round(vol*1e6,1),'cm3','frac verts normal outward',round(float(outer.mean()),2),
      'thickness mm pct',np.nanpercentile(th*1000,[10,50,90]).round(2),'nan frac',round(float(np.isnan(th).mean()),2),
      'body pairs',len(a))
    print('   signed dist mm pct outer-normal verts',np.percentile(s[outer]*1000,[1,10,50,90]).round(2),' inner-normal verts',np.percentile(s[~outer]*1000,[1,10,50,90]).round(2))
