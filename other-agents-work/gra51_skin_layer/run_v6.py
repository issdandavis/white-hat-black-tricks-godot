import numpy as np, sys, time, json
sys.path.insert(0, '.')
from solve6 import solve6
from fastlayer import SkinLayer
who, act, fr = sys.argv[1], sys.argv[2], int(sys.argv[3])
cloths_l = sys.argv[4].split(','); gap = float(sys.argv[5]); tag = sys.argv[6]
kw = dict(smooth_iters=int(sys.argv[8])) if len(sys.argv) > 8 else {}
mi = int(sys.argv[7]) if len(sys.argv) > 7 else 200
D = np.load(f'data/{who}_anim.npz'); fi = int(np.argmin(np.abs(D['frames|' + act] - fr)))
V = D[f'{who.capitalize()}_Body|' + act][fi].astype(float); T = D[f'{who.capitalize()}_Body|tris']
L = SkinLayer(V, T); labels = L.lab[L.inv]
cloths = {c: (D[c + '|' + act][fi].astype(float), D[c + '|tris']) for c in cloths_l}
t0 = time.time()
V2, C2, hist, res = solve6(V, T, cloths, gap=gap, verbose=True, max_iter=mi, labels=labels, **kw)
res['time_s'] = round(time.time() - t0, 1)
print('RESULT', json.dumps(res), flush=True)
out = dict(V0=V, V=V2, T=T)
for c in cloths_l:
    out[c + '_C0'] = cloths[c][0]; out[c + '_C'] = C2[c]; out[c + '_TC'] = cloths[c][1]
np.savez(f'data/solved_{tag}_{who}_{act}_{fr}.npz', **out)
