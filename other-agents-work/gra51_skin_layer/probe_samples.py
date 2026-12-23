import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs

def tri_samples(C, TC, levels=(1,)):
    """barycentric sample points per triangle: returns P (m,3), tri index (m,), bary (m,3)"""
    A,B,Cc=C[TC[:,0]],C[TC[:,1]],C[TC[:,2]]
    barys=[]
    for n in levels:
        for i in range(n+1):
            for j in range(n+1-i):
                a=(i+1/3)/(n+1); b=(j+1/3)/(n+1); c=1-a-b
                if c< -1e-9: continue
                barys.append((a,b,c))
    # always include centroid and edge midpoints
    barys += [(1/3,1/3,1/3),(0.5,0.5,0),(0,0.5,0.5),(0.5,0,0.5)]
    B_=np.unique(np.round(np.array(barys),6),axis=0)
    nt=len(TC)
    P=np.concatenate([b[0]*A+b[1]*B+b[2]*Cc for b in B_])
    ti=np.tile(np.arange(nt),len(B_))
    bw=np.repeat(B_,nt,axis=0)
    return P,ti,bw

if __name__=='__main__':
  D=np.load('/workspace/gra51_skin_layer/data/jules_anim.npz')
  V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
  L=SkinLayer(V,T)
  S=np.load('/workspace/gra51_skin_layer/data/solved_g1_jules_idle_55_Jules_Hoodie.npz')
  TC=S['TC']
  for nm,C in (('before',S['C0'].astype(float)),('after',S['C'].astype(float))):
    a,b=overlap_pairs(L.mesh,TriMesh(C,TC)); ct=np.unique(b)
    for lv in [(1,),(2,),(3,),(4,)]:
      P,ti,bw=tri_samples(C,TC,lv)
      s=L.signed(P,method='wind')[0]
      hit=np.unique(ti[s<0.001])
      miss=np.setdiff1d(ct,hit)
      extra=np.setdiff1d(hit,ct)
      print(nm,'levels',lv,'samples/tri',len(P)//len(TC),'overlap tris',len(ct),'tris with sample<1mm',len(hit),'overlap tris missed',len(miss),'extra',len(extra))
  S=np.load('/workspace/gra51_skin_layer/data/solved_g1_jules_idle_55_Jules_Jeans.npz')
  TC=S['TC']
  for nm,C in (('jeans before',S['C0'].astype(float)),('jeans after',S['C'].astype(float))):
    a,b=overlap_pairs(L.mesh,TriMesh(C,TC)); ct=np.unique(b)
    sw=L.signed(C,method='wind')[0]
    print(nm,'overlap tris',len(ct),'verts inside',int((sw<0).sum()),'min s mm',round(sw.min()*1000,3), 'verts <1mm', int((sw<0.001).sum()))
    for lv in [(2,),(4,),(6,)]:
      P,ti,bw=tri_samples(C,TC,lv)
      s=L.signed(P,method='wind')[0]
      hit=np.unique(ti[s<0.001]); miss=np.setdiff1d(ct,hit)
      print('  levels',lv,'samples/tri',len(P)//len(TC),'missed overlap tris',len(miss))
    if len(ct):
      pts=C[TC[ct]].reshape(-1,3); print('  overlap bbox',pts.min(0).round(3),pts.max(0).round(3))
      e=np.linalg.norm(C[TC[ct][:,0]]-C[TC[ct][:,1]],axis=1); print('  overlap tri edge len mm median',np.median(e)*1000)
