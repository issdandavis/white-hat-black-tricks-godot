# Probe why the interior never forms a lattice: the field right after the random seeding,
# dt dependence, and whether the clamped shell (Dirichlet V=0.85) suppresses the inside.
import numpy as np, warnings, json
from scipy.ndimage import convolve, gaussian_filter
warnings.filterwarnings("ignore")
NZ, NY, NX = 80, 64, 64

def setup(seed_mode="pasted"):
    z, y, x = np.ogrid[:NZ, :NY, :NX]
    radius = np.broadcast_to(np.sqrt((y - 32.0)**2 + (x - 32.0)**2), (NZ, NY, NX))
    bm = radius <= 28.0; cs = (radius > 22.0) & bm
    rng = np.random.default_rng(42)
    U = np.ones((NZ, NY, NX), np.float32); V = np.zeros_like(U)
    if seed_mode == "pasted":
        s = (radius <= 22.0) & (rng.random((NZ, NY, NX)) < 0.08); V[s] = 0.5; U[s] = 0.5
    elif seed_mode == "blocks":  # common Gray-Scott seeding: a few solid cubes of V
        for _ in range(40):
            zz, yy, xx = rng.integers(6, 74), rng.integers(14, 50), rng.integers(14, 50)
            if radius[zz, yy, xx] <= 18:
                V[zz-2:zz+3, yy-2:yy+3, xx-2:xx+3] = 0.5; U[zz-2:zz+3, yy-2:yy+3, xx-2:xx+3] = 0.25
    return U, V, bm, cs, radius

def kern(kz, kxy):
    k = np.zeros((3, 3, 3), np.float32); k[1, 1, 1] = -(2*kz + 4*kxy)
    k[0, 1, 1] = k[2, 1, 1] = kz; k[1, 0, 1] = k[1, 2, 1] = kxy; k[1, 1, 0] = k[1, 1, 2] = kxy
    return k

def run(steps, dt, F=0.035, k=0.060, kz=1.4, kxy=1.0, clamp=True, seed_mode="pasted", Du=0.16, Dv=0.08):
    U, V, bm, cs, radius = setup(seed_mode); K = kern(kz, kxy)
    for _ in range(steps):
        Lu = convolve(U, K, mode='nearest'); Lv = convolve(V, K, mode='nearest')
        uvv = U * V * V
        U += dt * (Du * Lu - uvv + F * (1.0 - U)); V += dt * (Dv * Lv + uvv - (F + k) * V)
        if clamp: V[cs] = 0.85
        V[~bm] = 0.0; U[~bm] = 1.0
    return U, V, bm, cs, radius

U, V, bm, cs, radius = setup()
core = (radius <= 20).copy(); core[:3] = False; core[-3:] = False
inner = bm & ~cs
print("seed voxels in cavity:", int(((V == 0.5) & inner).sum()), "of", int(inner.sum()))
sm = gaussian_filter(V, 1.0)
print("after gaussian blur sigma1 (what one diffusion step roughly does): max V in cavity %.4f, frac>0.25 %.4f" % (V[inner].max() and sm[inner].max(), (sm[inner] > 0.25).mean()))

def summ(tag, V, bm, cs, radius):
    b = V > 0.25; inner = bm & ~cs
    prof = []
    for r0 in range(0, 22, 3):
        sel = (radius >= r0) & (radius < r0 + 3) & inner; sel = sel.copy(); sel[:3] = False; sel[-3:] = False
        prof.append(round(float(b[sel].mean()), 3))
    # variation along Z of the core pattern: std over z of cross-section core bone frac
    zf = [b[z][core[z]].mean() for z in range(3, 77)]
    print(f"{tag:48s} core bone {b[core].mean():.3f}  interior bone {b[inner].mean():.3f}  radial {prof}  z-variation(std) {np.std(zf):.3f}  nan {(~np.isfinite(V)).sum()}")
    return b

out = {}
for tag, kw in [
    ("pasted dt1", dict(steps=600, dt=1.0)),
    ("dt0.5 600", dict(steps=600, dt=0.5)),
    ("dt0.5 2400", dict(steps=2400, dt=0.5)),
    ("dt0.5 2400 no shell clamp", dict(steps=2400, dt=0.5, clamp=False)),
    ("dt0.5 2400 blocks seed", dict(steps=2400, dt=0.5, seed_mode="blocks")),
    ("dt0.5 2400 blocks seed no clamp", dict(steps=2400, dt=0.5, seed_mode="blocks", clamp=False)),
    ("dt1 Du0.08 Dv0.04 (half diffusion) 1200", dict(steps=1200, dt=1.0, Du=0.08, Dv=0.04)),
    ("dt1 Du0.08 Dv0.04 blocks 1200", dict(steps=1200, dt=1.0, Du=0.08, Dv=0.04, seed_mode="blocks")),
]:
    U, V, bm, cs, radius = run(**kw)
    b = summ(tag, V, bm, cs, radius)
    np.savez_compressed("probe_" + tag.replace(" ", "_").replace("(", "").replace(")", "") + ".npz", V=V)
