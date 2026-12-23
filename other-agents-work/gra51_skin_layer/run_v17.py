import numpy as np, sys, time
sys.path.insert(0, '.')
from solve16 import solve16
levels = int(sys.argv[1]); tag = sys.argv[2]; mi = int(sys.argv[3]) if len(sys.argv) > 3 else 200
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
C = D['Jules_Hoodie|idle'][54].astype(float); TC = D['Jules_Hoodie|tris']
t0 = time.time()
C2, TC2, Cb = solve16(V, T, C, TC, levels=levels, max_iter=mi, snap_prefix=f'data/snap_{tag}')
np.savez(f'data/solved_{tag}.npz', V0=V, V=V, T=T, Jules_Hoodie_C0=C, Jules_Hoodie_origC=C, Jules_Hoodie_C=C2, Jules_Hoodie_TC=TC2, Jules_Hoodie_best=Cb)
print('done', round(time.time()-t0, 1), flush=True)
