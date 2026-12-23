import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
CASES = [('jules', 'idle', 55, ['Jules_Hoodie', 'Jules_Jeans']),
         ('mara', 'idle', 65, ['Mara_Top', 'Mara_Pants', 'Mara_Apron']),
         ('mara', 'walk', 29, ['Mara_Apron'])]
for who, act, frame, cloths in CASES:
    W = who.capitalize()
    D = np.load(f'data/{who}_anim.npz')
    fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
    V = D[f'{W}_Body|' + act][fi].astype(float); T = D[f'{W}_Body|tris']
    L = SkinLayer(V, T)
    lab = L.lab[L.inv[T[:, 0]]]
    comps = sorted(set(lab.tolist()))
    info = []
    for c in comps:
        P = V[np.unique(T[lab == c])]
        info.append((c, len(np.where(lab==c)[0]), P.min(0).round(3).tolist(), P.max(0).round(3).tolist()))
    print(who, act, frame, 'frameidx', fi, 'comps', info)
    for cl in cloths:
        C = D[cl + '|' + act][fi].astype(float); TC = D[cl + '|tris']
        a, b = overlap_pairs(TriMesh(V, T), TriMesh(C, TC))
        cnt = {int(c): int((lab[a] == c).sum()) for c in comps}
        print('   ', cl, 'pairs', len(a), 'by body comp', cnt)
