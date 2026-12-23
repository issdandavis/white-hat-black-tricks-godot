import numpy as np, sys, json, time
exec(open('/workspace/gra51_skin_layer/solver.py').read())
who, act, frame = 'jules', 'idle', 55
D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
V = D['Jules_Body|' + act][fi].astype(np.float64); T = D['Jules_Body|tris']
t0 = time.time()
L = SkinLayer(V, T, delta=0.0002)
print('layer built', round(time.time() - t0, 2))
for c in ['Jules_Hoodie', 'Jules_Jeans']:
    C = D[c + '|' + act][fi].astype(np.float64); TC = D[c + '|tris']
    print(c, 'before shell pairs', L.intersections(C, TC)[0], 'body pairs', len(L.bvh_body.overlap(bvh(C, TC))))
    t0 = time.time()
    C2, hist, res = solve(L, C, TC, gap=0.001, step_max=0.00025)
    print(c, json.dumps(res), 'time', round(time.time() - t0, 1))
    for h in hist[::max(1, len(hist)//15)]: print('  ', h)
    print('  last', hist[-1])
    np.save(f'/workspace/gra51_skin_layer/data/test_{c}.npy', C2)

