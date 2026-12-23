import numpy as np, sys, json, time
sys.path.insert(0, '/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastsolve import solve, measure
from fastgeom import TriMesh, overlap_pairs
CASES = [('jules', 'idle', 55, ['Jules_Hoodie', 'Jules_Jeans']),
         ('mara', 'idle', 65, ['Mara_Top', 'Mara_Pants', 'Mara_Apron']),
         ('mara', 'walk', 29, ['Mara_Apron'])]
gap = float(sys.argv[1]) if len(sys.argv) > 1 else 0.001
tag = sys.argv[2] if len(sys.argv) > 2 else 'g1'
out = {}
for who, act, frame, cloths in CASES:
    W = who.capitalize()
    D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
    fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
    V = D[f'{W}_Body|' + act][fi].astype(np.float64); T = D[f'{W}_Body|tris']
    L = SkinLayer(V, T, delta=0.0002)
    body = TriMesh(V, T)
    for c in cloths:
        C = D[c + '|' + act][fi].astype(np.float64); TC = D[c + '|tris']
        b0 = len(overlap_pairs(body, TriMesh(C, TC))[0])
        m0 = measure(L, C, TC, gap)
        t0 = time.time()
        C2, hist, res = solve(L, C, TC, gap=gap)
        dt = time.time() - t0
        b1 = len(overlap_pairs(body, TriMesh(C2, TC))[0])
        res.update(body_pairs_before=b0, body_pairs_after=b1, shell_pairs_before=m0['pairs'], viol_before=m0['n_viol'],
                   max_pen_before_mm=m0['max_pen'] * 1000, time_s=round(dt, 1), gap_mm=gap * 1000)
        key = f'{who}_{act}_{frame}_{c}'
        out[key] = dict(res=res, hist=hist)
        np.savez(f'/workspace/gra51_skin_layer/data/solved_{tag}_{key}.npz', C0=C, C=C2, TC=TC)
        print(key, json.dumps(res), flush=True)
json.dump(out, open(f'/workspace/gra51_skin_layer/data/solve_{tag}.json', 'w'))
