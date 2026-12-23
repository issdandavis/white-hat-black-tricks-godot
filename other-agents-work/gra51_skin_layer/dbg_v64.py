import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
LB=SkinLayer(V,T); body=TriMesh(V,T)
def subdivide(C,TC,levels,region=None):
    C=C.tolist(); TC=[tuple(t) for t in TC]
    for lv in range(levels):
        mid={}; newT=[]
        def mp(a,b):
            k=(min(a,b),max(a,b))
            if k not in mid:
                mid[k]=len(C); C.append(((np.array(C[a])+np.array(C[b]))/2).tolist())
            return mid[k]
        for t in TC:
            a,b,c=t
            ab,bc,ca=mp(a,b),mp(b,c),mp(c,a)
            newT+= [(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)]
        TC=newT
    return np.array(C),np.array(TC)
for c in ['Jules_Hoodie','Jules_Jeans']:
  C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
  for lv in [0,1,2]:
    C2,T2=subdivide(C,TC,lv)
    SP=Samples(C2,T2,3 if lv<2 else 2)
    P=SP.points(C2); s=LB.signed(P,method='rim')[0]
    pr=len(overlap_pairs(body,TriMesh(C2,T2))[0])
    sv=LB.signed(C2,method='rim')[0]
    print(c,'levels',lv,'tris',len(T2),'verts',len(C2),'pairs',pr,'inside samples',(s<0).sum(),'deepest %.2f'%(-s.min()*1000),'verts inside',(sv<0).sum(),'deepest vert %.2f'%(-sv.min()*1000), flush=True)
