import numpy as np, sys, time, json
sys.path.insert(0, '.')
from solve12 import solve12
who, act, fr = sys.argv[1], sys.argv[2], int(sys.argv[3])
cloths_l = sys.argv[4].split(','); gap = float(sys.argv[5]); tag = sys.argv[6]
mi = int(sys.argv[7]) if len(sys.argv) > 7 else 40
lv = int(sys.argv[8]) if len(sys.argv) > 8 else 2
step_max = float(sys.argv[9]) if len(sys.argv) > 9 else 0.002
D = np.load(f'data/{who}_anim.npz'); fi = int(np.argmin(np.abs(D['frames|' + act] - fr)))
V = D[f'{who.capitalize()}_Body|' + act][fi].astype(float); T = D[f'{who.capitalize()}_Body|tris']
cloths = {c: (D[c + '|' + act][fi].astype(float), D[c + '|tris']) for c in cloths_l}
t0 = time.time()
def snap(it, Cs, info):
    out = dict(V0=V, V=V, T=T)
    for c in cloths_l:
        out[c + '_C0'] = info[c]['C0']; out[c + '_C'] = Cs[c]; out[c + '_TC'] = info[c]['TC']
        out[c + '_origC'] = cloths[c][0]; out[c + '_origTC'] = cloths[c][1]
    np.savez(f'data/snap_{tag}_{who}_{act}_{fr}.npz', **out)
C2, T2, hist, res = solve12(V, T, cloths, gap=gap, verbose=True, max_iter=mi, levels=lv, step_max=step_max, snap_cb=snap)
print('RESULT', json.dumps(res), 'time', round(time.time() - t0, 1), flush=True)
out = dict(V0=V, V=V, T=T)
for c in cloths_l:
    out[c + '_C0'] = cloths[c][0]; out[c + '_C'] = C2[c]; out[c + '_TC'] = T2[c]
np.savez(f'data/solved_{tag}_{who}_{act}_{fr}.npz', **out)
json.dump(dict(res=res, hist=hist), open(f'data/solve_{tag}_{who}_{act}_{fr}.json', 'w'))
