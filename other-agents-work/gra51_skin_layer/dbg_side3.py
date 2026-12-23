import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
S=np.load('data/solved_v6s0_jules_idle_55.npz')
V0=S['V0']; V=S['V']; T=S['T']
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    F=ClosedField(C,TC)
    a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
    bt=np.unique(a)
    sv=F.signed(V)[0]
    allout=0; somein=0
    for t in bt:
        if (sv[T[t]]>=0).all(): allout+=1
        else: somein+=1
    print(c,'after: overlapping body tris',len(bt),'all corners outside cloth',allout,'some corner inside',somein)
    # cloth verts inside body after
    sb=SkinLayer(V,T).signed(C,method='rim')[0]
    print('   cloth verts inside body after',int((sb<0).sum()),'min mm',round(sb.min()*1000,2))
    # body triangles overlap: check edge midpoints of body tris
    mids=[]
    for t in bt:
        p=V[T[t]]
        mids += [ (p[0]+p[1])/2,(p[1]+p[2])/2,(p[2]+p[0])/2, p.mean(0)]
    mids=np.array(mids); sm=F.signed(mids)[0]
    print('   edge-mid/centroid samples of overlapping body tris inside cloth solid:',int((sm<0).sum()),'of',len(sm),'min mm',round(sm.min()*1000,2))
