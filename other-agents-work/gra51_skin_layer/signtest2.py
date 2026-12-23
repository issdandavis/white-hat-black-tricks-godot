import numpy as np, sys, time
exec(open('/workspace/gra51_skin_layer/signtest.py').read().split('for who, act')[0])
who, act, frame, c = 'jules', 'idle', 55, 'Jules_Hoodie'
D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
fi = 54
V = D['Jules_Body|idle'][fi].astype(np.float64); T = D['Jules_Body|tris']
L = SkinLayer(V, T, 0.0)
bm = boundary_mask_w(len(L.VW), L.TW); BV = L.VW[bm]
from mathutils.kdtree import KDTree
kd = KDTree(len(BV))
for i, p in enumerate(BV): kd.insert(tuple(p), i)
kd.balance()
C = D[c + '|idle'][fi].astype(np.float64)
cp=[];nn=[];dd=[];fi_=[]
for p in C:
    loc, n, f, d = L.bvh.find_nearest(tuple(p)); cp.append(loc); nn.append(n); dd.append(d); fi_.append(f)
cp=np.array(cp); nn=np.array(nn); dd=np.array(dd); fi_=np.array(fi_)
sgn = np.sign(np.einsum('ij,ij->i', C - cp, nn))
db = np.array([kd.find(tuple(p))[2] for p in cp])
idx = np.where(dd < 0.04)[0]
ins = L.inside(C[idx])
dis = idx[(np.where(ins, -1, 1) != sgn[idx]) & (db[idx] > 0.002)]
# component of hit face
for i in dis:
    tri = T[fi_[i]]
    comp = L.lab[L.inv[tri[0]]]
    print(i, 'C', C[i].round(3), 'cp', cp[i].round(3), 'n', nn[i].round(2), 'd_mm', round(dd[i]*1000,1), 'sgn', sgn[i], 'db_mm', round(db[i]*1000,1), 'comp', comp, 'inside', bool(L.inside(C[i:i+1])[0]))

