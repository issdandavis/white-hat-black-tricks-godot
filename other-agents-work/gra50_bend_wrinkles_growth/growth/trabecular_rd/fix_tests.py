# Candidate fixes toward an actual lattice: compact seeds, no Dirichlet shell, periodic/closed ends.
import numpy as np, warnings, json
from scipy.ndimage import convolve, distance_transform_edt
warnings.filterwarnings("ignore")
NZ, NY, NX = 80, 64, 64

def run(steps=3000, dt=1.0, F=0.030, k=0.057, Du=0.16, Dv=0.08, kz=1.4, kxy=1.0, seed="blocks",
        shell_mode="none", ends_closed=True, seed_p=0.02):
    K = np.zeros((3, 3, 3), np.float32); K[1, 1, 1] = -(2*kz + 4*kxy)
    K[0, 1, 1] = K[2, 1, 1] = kz; K[1, 0, 1] = K[1, 2, 1] = kxy; K[1, 1, 0] = K[1, 1, 2] = kxy
    z, y, x = np.ogrid[:NZ, :NY, :NX]
    radius = np.broadcast_to(np.sqrt((y - 32.0)**2 + (x - 32.0)**2), (NZ, NY, NX))
    bm = radius <= 28.0; cs = (radius > 22.0) & bm
    zz = np.broadcast_to(z, (NZ, NY, NX))
    if ends_closed:
        cs = cs | (bm & ((zz < 4) | (zz >= NZ - 4)))
    rng = np.random.default_rng(42)
    U = np.ones((NZ, NY, NX), np.float32); V = np.zeros_like(U)
    cav = bm & ~cs
    if seed == "pasted":
        s = (radius <= 22.0) & (rng.random((NZ, NY, NX)) < 0.08); V[s] = 0.5; U[s] = 0.5
    else:
        # compact blobs: threshold smoothed noise -> patches a few voxels wide
        from scipy.ndimage import gaussian_filter
        n = gaussian_filter(rng.random((NZ, NY, NX)), 1.2)
        thr = np.quantile(n[cav], 1 - seed_p * 8)
        s = cav & (n > thr); V[s] = 0.5; U[s] = 0.25
    for _ in range(steps):
        Lu = convolve(U, K, mode='nearest'); Lv = convolve(V, K, mode='nearest')
        uvv = U * V * V
        U += dt * (Du * Lu - uvv + F * (1.0 - U)); V += dt * (Dv * Lv + uvv - (F + k) * V)
        if shell_mode == "dirichlet": V[cs] = 0.85
        elif shell_mode == "both": V[cs] = 0.85; U[cs] = 0.25
        V[~bm] = 0.0; U[~bm] = 1.0
    return V, bm, cs, cav, radius

def summ(tag, V, bm, cs, cav):
    b = V > 0.25
    core = cav.copy(); core[:6] = False; core[-6:] = False
    zf = [b[zz][core[zz]].mean() for zz in range(6, 74)]
    edt = distance_transform_edt(b)
    th = 2 * edt[b & core].mean() if (b & core).any() else 0
    print(f"{tag:60s} core bone {b[core].mean():.3f}  z-var {np.std(zf):.3f}  thick {th:.2f}  nan {(~np.isfinite(V)).sum()}", flush=True)
    return b

cases = [
  ("A blocks, no clamp, closed ends, dt1 Du .08 Dv .04", dict(dt=1.0, Du=0.08, Dv=0.04, shell_mode="none")),
  ("B blobs, no clamp, closed ends, dt1 Du .08 Dv .04", dict(dt=1.0, Du=0.08, Dv=0.04, shell_mode="none", seed="blobs")),
  ("C blobs, no clamp, dt0.5", dict(dt=0.5, shell_mode="none", seed="blobs")),
  ("D blobs, shell both V&U set, dt0.5", dict(dt=0.5, shell_mode="both", seed="blobs")),
  ("E blobs, dirichlet shell, dt0.5", dict(dt=0.5, shell_mode="dirichlet", seed="blobs")),
  ("F blobs, no clamp, dt0.5, F.037 k.061 (worm regime)", dict(dt=0.5, shell_mode="none", seed="blobs", F=0.037, k=0.061)),
  ("G blobs, no clamp, dt0.5, F.025 k.055", dict(dt=0.5, shell_mode="none", seed="blobs", F=0.025, k=0.055)),
]
for tag, kw in cases:
    V, bm, cs, cav, radius = run(**kw)
    summ(tag, V, bm, cs, cav)
    np.savez_compressed("fix_" + tag.split()[0] + ".npz", V=V, bone_mask=bm, cortical_shell=cs)
