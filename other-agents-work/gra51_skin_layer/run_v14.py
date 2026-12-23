import numpy as np, sys, time, json
sys.path.insert(0, '.')
from solve13 import solve13
who, act, fr, cloth, tag = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
mi = int(sys.argv[6]) if len(sys.argv) > 6 else 30
D = np.load(f'data/{who}_anim.npz'); fi = int(np.argmin(np.abs(D['frames|' + act] - fr)))
V = D[f'{who.capitalize()}_Body|' + act][fi].astype(float); T = D[f'{who.capitalize()}_Body|tris']
C = D[cloth + '|' + act][fi].astype(float); TC = D[cloth + '|tris']
t0 = time.time()
def snap(it, Cx):
    np.savez(f'data/snap_{tag}_{who}_{act}_{fr}.npz', V0=V, V=V, T=T, **{cloth + '_C0': C, cloth + '_C': Cx, cloth + '_TC': TC})
C2, hist, res = solve13(V, T, C, TC, max_iter=mi, snap_cb=snap)
print('RESULT', json.dumps(res), 'time', round(time.time() - t0, 1), flush=True)
np.savez(f'data/solved_{tag}_{who}_{act}_{fr}.npz', V0=V, V=V, T=T, **{cloth + '_C0': C, cloth + '_C': C2, cloth + '_TC': TC})
json.dump(dict(res=res, hist=[h for h in hist]), open(f'data/solve_{tag}_{who}_{act}_{fr}.json', 'w'), default=float)
