import numpy as np, sys, time
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
SP=Samples(C,TC,3); P=SP.points(C)
t=time.time(); s,CP,fi,N,d=L.signed(P,method='rim'); print('full',time.time()-t)
# distance to body vertices
dv=cKDTree(V).query(P)[0]
for th in [0.03,0.05]:
    m=dv<th
    print('th',th,'count',m.sum())
    t=time.time(); s2=L.signed(P[m],method='rim')[0]; print('  partial',time.time()-t, 'max diff', np.abs(s2-s[m]).max(), 'min s outside', s[~m].min())
