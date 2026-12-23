import numpy as np, sys, time, json
sys.path.insert(0, '.')
from solve5 import solve5
from fastlayer import SkinLayer
who, act, fr = sys.argv[1], sys.argv[2], int(sys.argv[3])
cloths_l = sys.argv[4].split(','); gap = float(sys.argv[5]); share = float(sys.argv[6]); tag = sys.argv[7]
mi = int(sys.argv[8]) if len(sys.argv) > 8 else 250
D = np.load(f'data/{who}_anim.npz'); fi = int(np.argmin(np.abs(D['frames|' + act] - fr)))
V = D[f'{who.capitalize()}_Body|' + act][fi].astype(float); T = D[f'{who.capitalize()}_Body|tris']
L = SkinLayer(V, T)
cloths = {c: (D[c + '|' + act][fi].astype(float), D[c + '|tris']) for c in cloths_l}
t0 = time.time()
V2, C2, hist, res = solve5(L, V, T, cloths, gap=gap, skin_share=share, verbose=True, max_iter=mi)
res['time_s'] = round(time.time() - t0, 1)
print('RESULT', json.dumps(res), flush=True)
out = dict(V0=V, V=V2, T=T)
for c in cloths_l:
    out[c + '_C0'] = cloths[c][0]; out[c + '_C'] = C2[c]; out[c + '_TC'] = cloths[c][1]
np.savez(f'data/solved_{tag}_{who}_{act}_{fr}.npz', **out)
json.dump(dict(res=res, hist=hist), open(f'data/solve_{tag}_{who}_{act}_{fr}.json', 'w'))
