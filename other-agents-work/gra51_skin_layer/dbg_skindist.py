import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer
CASES = [('jules', 'idle', 55, ['Jules_Hoodie', 'Jules_Jeans']),
         ('mara', 'idle', 65, ['Mara_Top', 'Mara_Pants', 'Mara_Apron']),
         ('mara', 'walk', 29, ['Mara_Apron'])]
for who, act, frame, cloths in CASES:
    W = who.capitalize()
    D = np.load(f'data/{who}_anim.npz'); fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
    V = D[f'{W}_Body|' + act][fi].astype(float); T = D[f'{W}_Body|tris']
    L = SkinLayer(V, T); vl = L.lab[L.inv]
    for cl in cloths:
        C = D[cl + '|' + act][fi].astype(float); TC = D[cl + '|tris']
        F = ClosedField(C, TC); s, CP, dv = F.signed(V)
        out = []
        for c in sorted(set(vl.tolist())):
            m = vl == c
            out.append((c, int(((s < 0) & m).sum()), int(((s < 0.001) & (s >= 0) & m).sum()), int(((s < 0.003) & (s >= 0) & m).sum())))
        print(who, cl, 'per body comp (comp, verts inside cloth, 0<=s<1mm, 1<=? 0<=s<3mm):', out, 'deepest mm', round(s.min()*1000, 2))
