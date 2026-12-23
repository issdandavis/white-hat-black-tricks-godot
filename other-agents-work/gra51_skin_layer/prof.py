import numpy as np, sys, time
exec(open('/workspace/gra51_skin_layer/solver.py').read())
D = np.load('/workspace/gra51_skin_layer/data/jules_anim.npz')
fi = 54
V = D['Jules_Body|idle'][fi].astype(np.float64); T = D['Jules_Body|tris']
t0=time.time(); L = SkinLayer(V, T, 0.0002); print('layer', time.time()-t0, 'comps', len(L.comps), flush=True)
C = D['Jules_Hoodie|idle'][fi].astype(np.float64); TC = D['Jules_Hoodie|tris']
t0=time.time()
res=[L.bvh.find_nearest(tuple(p)) for p in C]
print('find_nearest all hoodie', time.time()-t0, flush=True)
t0=time.time(); print('overlap', len(L.bvh.overlap(bvh(C,TC))), time.time()-t0, flush=True)
cand = C[:1500]
for Tc in L.comps:
    t0=time.time(); w = winding_number(cand, L.VW, Tc); print('winding comp', len(Tc), time.time()-t0, flush=True)

