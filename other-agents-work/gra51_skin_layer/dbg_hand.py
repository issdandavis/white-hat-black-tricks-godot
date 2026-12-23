import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer, winding_batch
from fastgeom import TriMesh, overlap_pairs
from skinclip import weld, vertex_normals
CASES = [('jules', 'idle', 55, ['Jules_Hoodie', 'Jules_Jeans']),
         ('mara', 'idle', 65, ['Mara_Top', 'Mara_Pants', 'Mara_Apron']),
         ('mara', 'walk', 29, ['Mara_Apron'])]
for who, act, frame, cloths in CASES:
    W = who.capitalize()
    D = np.load(f'data/{who}_anim.npz'); fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
    V = D[f'{W}_Body|' + act][fi].astype(float); T = D[f'{W}_Body|tris']
    L = SkinLayer(V, T); lab = L.lab[L.inv[T[:, 0]]]
    for cl in cloths:
        C = D[cl + '|' + act][fi].astype(float); TC = D[cl + '|tris']
        a, b = overlap_pairs(TriMesh(V, T), TriMesh(C, TC))
        # cloth vertices inside body?
        sc = L.signed(C, method='rim')[0]
        # body vertices inside cloth solid
        invc, CW, TW = weld(C, TC)
        w = winding_batch(V, CW, TW)
        inside_cloth = np.abs(w) > 0.5
        comps = sorted(set(lab.tolist()))
        vin = {int(c): int((inside_cloth & (L.lab[L.inv] == c)).sum()) for c in comps}
        print(who, act, frame, cl, 'pairs', len(a), 'cloth verts inside body', int((sc < 0).sum()), 'deepest cloth vert mm', round(sc.min()*1000, 2),
              'body verts inside cloth solid', vin)
