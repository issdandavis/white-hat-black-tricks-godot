import numpy as np, sys, time
exec(open('/workspace/gra51_skin_layer/solver.py').read())
from mathutils.bvhtree import BVHTree
def boundary_mask_w(n, TW):
    from collections import defaultdict
    cnt = defaultdict(int)
    for t in TW:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            cnt[(min(a, b), max(a, b))] += 1
    m = np.zeros(n, bool)
    for (a, b), c in cnt.items():
        if c == 1: m[a] = True; m[b] = True
    return m
for who, act, frame, cloths in [('jules','idle',55,['Jules_Hoodie','Jules_Jeans']), ('mara','idle',65,['Mara_Top','Mara_Pants','Mara_Apron']), ('mara','walk',29,['Mara_Top','Mara_Pants','Mara_Apron'])]:
    W = who.capitalize()
    D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
    fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
    V = D[f'{W}_Body|' + act][fi].astype(np.float64); T = D[f'{W}_Body|tris']
    L = SkinLayer(V, T, 0.0)
    bm = boundary_mask_w(len(L.VW), L.TW)
    BV = L.VW[bm]
    for c in cloths:
        C = D[c + '|' + act][fi].astype(np.float64); TC = D[c + '|tris']
        cp = []; nn = []; dd = []
        for p in C:
            loc, n, f, d = L.bvh.find_nearest(tuple(p)); cp.append(loc); nn.append(n); dd.append(d)
        cp = np.array(cp); nn = np.array(nn); dd = np.array(dd)
        sgn = np.sign(np.einsum('ij,ij->i', C - cp, nn))
        # distance from cp to boundary verts
        from mathutils.kdtree import KDTree
        kd = KDTree(len(BV))
        for i, p in enumerate(BV): kd.insert(tuple(p), i)
        kd.balance()
        db = np.array([kd.find(tuple(p))[2] for p in cp])
        near = dd < 0.04
        idx = np.where(near)[0]
        ins = L.inside(C[idx])
        wind_sign = np.where(ins, -1, 1)
        agree = wind_sign == sgn[idx]
        print(who, act, c, 'near', len(idx), 'disagree', int((~agree).sum()),
              'disagree & cp>2mm from rim', int((~agree & (db[idx] > 0.002)).sum()),
              'disagree & cp<=2mm', int((~agree & (db[idx] <= 0.002)).sum()),
              'inside', int(ins.sum()), 'inside & cp>2mm', int((ins & (db[idx] > 0.002)).sum()))

