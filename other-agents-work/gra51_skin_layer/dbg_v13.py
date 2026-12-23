import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
S=np.load('data/solved_v6s0_jules_idle_55.npz')
T=S['T']
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
SP=Samples(C,TC,3); P=SP.points(C)
for nm,V in [('before',S['V0']),('after v6',S['V'])]:
    L=SkinLayer(V,T)
    s,CP,fi,N,d=L.signed(P,method='rim')
    i=int(np.argmin(s))
    print(nm,'deepest cloth sample',P[i].round(4),'s %.2f'%(s[i]*1000),'closest body pt',CP[i].round(4),'body face',fi[i])
    # nearest body verts
    tr=cKDTree(V); dd,jj=tr.query(P[i],k=6)
    print('   nearest body verts dist mm',(dd*1000).round(2),'moved mm',np.linalg.norm(S['V'][jj]-S['V0'][jj],axis=1).round(4)*1000)
    # body faces of overlap near this point
    a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
    bf=np.unique(a)
    fc=V[T[bf]].mean(1)
    near=bf[np.linalg.norm(fc-P[i],axis=1)<0.015]
    print('   overlapping body faces within 15mm',len(near))
    mv=np.linalg.norm(S['V']-S['V0'],axis=1)
    print('   their verts moved mm pct',np.percentile(mv[np.unique(T[near])]*1000,[0,50,100]).round(2) if len(near) else None)
# how many body verts moved and where
mv=np.linalg.norm(S['V']-S['V0'],axis=1)
print('moved >0.1mm',int((mv>1e-4).sum()),'max',mv.max()*1000)
