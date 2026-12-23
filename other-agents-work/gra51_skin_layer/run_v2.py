import numpy as np, sys, json, time
sys.path.insert(0, '/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from solve2 import solve2, Samples, sample_measure
CASES = [('jules', 'idle', 55, ['Jules_Hoodie', 'Jules_Jeans']),
         ('mara', 'idle', 65, ['Mara_Top', 'Mara_Pants', 'Mara_Apron']),
         ('mara', 'walk', 29, ['Mara_Apron'])]
gap = float(sys.argv[1]); tag = sys.argv[2]
only = sys.argv[3] if len(sys.argv) > 3 else None
out = {}
for who, act, frame, cloths in CASES:
    W = who.capitalize()
    D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
    fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
    V = D[f'{W}_Body|' + act][fi].astype(np.float64); T = D[f'{W}_Body|tris']
    L = SkinLayer(V, T, delta=0.0002)
    body = TriMesh(V, T)
    for c in cloths:
        key = f'{who}_{act}_{frame}_{c}'
        if only and only not in key: continue
        C = D[c + '|' + act][fi].astype(np.float64); TC = D[c + '|tris']
        SP = Samples(C, TC, 3)
        b0 = len(overlap_pairs(body, TriMesh(C, TC))[0])
        m0 = sample_measure(L, C, TC, SP, gap)
        t0 = time.time()
        C2, hist, res = solve2(L, C, TC, gap=gap, body=body, verbose=True)
        dt = time.time() - t0
        res.update(body_pairs_before=b0, sample_viol_before=m0['n_viol'], shell_pairs_before=m0['pairs'],
                   max_pen_before_mm=m0['max_pen'] * 1000, time_s=round(dt, 1), gap_mm=gap * 1000)
        out[key] = dict(res=res, hist=hist)
        np.savez(f'/workspace/gra51_skin_layer/data/solved_{tag}_{key}.npz', C0=C, C=C2, TC=TC)
        print('RESULT', key, json.dumps(res), flush=True)
        json.dump(out, open(f'/workspace/gra51_skin_layer/data/solve_{tag}.json', 'w'))
