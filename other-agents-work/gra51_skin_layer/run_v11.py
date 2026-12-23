import numpy as np, sys, time, json
sys.path.insert(0, '.')
from solve10 import solve10
who, act, fr = sys.argv[1], sys.argv[2], int(sys.argv[3])
cloths_l = sys.argv[4].split(','); gap = float(sys.argv[5]); tag = sys.argv[6]
mi = int(sys.argv[7]) if len(sys.argv) > 7 else 40
assign = sys.argv[8] if len(sys.argv) > 8 else 'avg'
step_max = float(sys.argv[9]) if len(sys.argv) > 9 else 0.0015
step_frac = float(sys.argv[10]) if len(sys.argv) > 10 else 0.5
D = np.load(f'data/{who}_anim.npz'); fi = int(np.argmin(np.abs(D['frames|' + act] - fr)))
V = D[f'{who.capitalize()}_Body|' + act][fi].astype(float); T = D[f'{who.capitalize()}_Body|tris']
cloths = {c: (D[c + '|' + act][fi].astype(float), D[c + '|tris']) for c in cloths_l}
t0 = time.time()
def snap(it, Cs):
    out = dict(V0=V, V=V, T=T)
    for c in cloths_l:
        out[c + '_C0'] = cloths[c][0]; out[c + '_C'] = Cs[c]; out[c + '_TC'] = cloths[c][1]
    np.savez(f'data/snap_{tag}_{who}_{act}_{fr}.npz', **out)
C2, hist, res = solve10(V, T, cloths, gap=gap, verbose=True, max_iter=mi, assign=assign, step_max=step_max, step_frac=step_frac, snap_cb=snap) if 'snap_cb' in solve10.__code__.co_varnames else (None,None,None)
print('RESULT', json.dumps(res), 'time', round(time.time() - t0, 1), flush=True)
out = dict(V0=V, V=V, T=T)
for c in cloths_l:
    out[c + '_C0'] = cloths[c][0]; out[c + '_C'] = C2[c]; out[c + '_TC'] = cloths[c][1]
np.savez(f'data/solved_{tag}_{who}_{act}_{fr}.npz', **out)
json.dump(dict(res=res, hist=hist), open(f'data/solve_{tag}_{who}_{act}_{fr}.json', 'w'))
