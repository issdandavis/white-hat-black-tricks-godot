import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
S=np.load('data/solved_v6s0_jules_idle_55.npz')
T=S['T']
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    for nm,V in [('before',S['V0']),('after v6',S['V'])]:
        L=SkinLayer(V,T)
        SP=Samples(C,TC,3); P=SP.points(C)
        s=L.signed(P,method='rim')[0]
        ins=s<0
        a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
        print(c,nm,'pairs',len(a),'cloth samples inside body',int(ins.sum()),'max depth mm',round(-s.min()*1000,2), 'sum depth mm', round(-s[ins].sum()*1000,1))
