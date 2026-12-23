# Sweep dt, steps, k and anisotropy; save final fields for slicing.
import numpy as np, warnings, json, time
from scipy.ndimage import convolve, label
warnings.filterwarnings("ignore")

def run(steps=600, dt=1.0, kz=1.4, kxy=1.0, k=0.060, F=0.035, clamp=True):
    NZ, NY, NX = 80, 64, 64
    Du, Dv = 0.16, 0.08
    kernel = np.zeros((3, 3, 3), dtype=np.float32)
    kernel[1, 1, 1] = -(2*kz + 4*kxy)
    kernel[0, 1, 1] = kernel[2, 1, 1] = kz
    kernel[1, 0, 1] = kernel[1, 2, 1] = kxy
    kernel[1, 1, 0] = kernel[1, 1, 2] = kxy
    z, y, x = np.ogrid[:NZ, :NY, :NX]
    radius = np.sqrt((y - 32.0)**2 + (x - 32.0)**2)
    bone_mask = np.broadcast_to(radius <= 28.0, (NZ, NY, NX)).copy()
    cortical_shell = np.broadcast_to(radius > 22.0, (NZ, NY, NX)) & bone_mask
    rng = np.random.default_rng(42)
    U = np.ones((NZ, NY, NX), dtype=np.float32); V = np.zeros_like(U)
    seed = (radius <= 22.0) & (rng.random((NZ, NY, NX)) < 0.08)
    V[seed] = 0.5; U[seed] = 0.5
    core = np.broadcast_to(radius <= 20.0, (NZ, NY, NX)) & bone_mask  # interior away from the clamped shell
    core = core.copy(); core[:3] = False; core[-3:] = False
    trace = []
    for step in range(steps):
        Lu = convolve(U, kernel, mode='nearest'); Lv = convolve(V, kernel, mode='nearest')
        uvv = U * V * V
        U += dt * (Du * Lu - uvv + F * (1.0 - U))
        V += dt * (Dv * Lv + uvv - (F + k) * V)
        if clamp: V[cortical_shell] = 0.85
        V[~bone_mask] = 0.0; U[~bone_mask] = 1.0
        if step % 100 == 99 or step == steps - 1:
            bb = (V > 0.25)
            trace.append((step + 1, float(bb[core].mean()) if np.isfinite(V[core]).all() else float('nan')))
    return U, V, bone_mask, cortical_shell, core, trace

def corr_lengths(b, mask):
    """Mean run length (voxels) of bone along each axis inside mask: longer along Z => vertical grain."""
    out = []
    for ax in (0, 1, 2):
        bb = np.moveaxis(b & mask, ax, 0); mm = np.moveaxis(mask, ax, 0)
        runs = []; cur = np.zeros(bb.shape[1:], int)
        for i in range(bb.shape[0]):
            cur = np.where(bb[i] & mm[i], cur + 1, 0)
            end = (cur > 0) & ~np.pad(bb[i+1] & mm[i+1] if i + 1 < bb.shape[0] else np.zeros_like(bb[i]), ((0,0),(0,0)))
            runs.extend(cur[end].tolist())
        out.append(float(np.mean(runs)) if runs else 0.0)
    return out

def metrics(V, bm, cs, core):
    b = V > 0.25
    interior = bm & ~cs
    m = dict(nan=int((~np.isfinite(V)).sum()),
             porosity_script=float(1 - b[bm].mean()),
             interior_bone=float(b[interior].mean()),
             core_bone=float(b[core].mean()),
             shell_bone=float(b[cs].mean()))
    if m["nan"] == 0:
        lab, n = label(b & bm)
        sizes = np.bincount(lab.ravel())[1:]
        m["bone_components"] = int(n)
        m["largest_component_frac"] = float(sizes.max() / sizes.sum()) if n else 0.0
        pores = ~b & interior
        lp, npl = label(pores)
        m["pore_components"] = int(npl)
        cl = corr_lengths(b, core)
        m["run_Z"], m["run_Y"], m["run_X"] = cl
        m["anisotropy_Z_over_XY"] = float(cl[0] / ((cl[1] + cl[2]) / 2)) if cl[1] + cl[2] > 0 else float('nan')
        # radial profile: bone fraction vs radius inside cavity
        zz, yy, xx = np.ogrid[:80, :64, :64]
        rad = np.broadcast_to(np.sqrt((yy - 32.0)**2 + (xx - 32.0)**2), (80, 64, 64))
        prof = []
        for r0 in range(0, 22, 3):
            sel = (rad >= r0) & (rad < r0 + 3) & interior; sel = sel.copy(); sel[:3] = False; sel[-3:] = False
            prof.append(round(float(b[sel].mean()), 3))
        m["radial_profile_0_22"] = prof
    return m

cases = [
    ("asis_dt1_k0.060", dict(dt=1.0)),
    ("dt0.5_k0.060", dict(dt=0.5)),
    ("dt0.5_k0.058", dict(dt=0.5, k=0.058)),
    ("dt0.5_k0.062", dict(dt=0.5, k=0.062)),
    ("dt0.5_k0.060_2400", dict(dt=0.5, steps=2400)),
    ("dt0.5_k0.058_2400", dict(dt=0.5, k=0.058, steps=2400)),
    ("dt0.5_k0.062_2400", dict(dt=0.5, k=0.062, steps=2400)),
    ("dt0.5_iso_k0.060_2400", dict(dt=0.5, kz=1.0, steps=2400)),
    ("dt0.5_strong_k0.060_2400", dict(dt=0.5, kz=2.5, kxy=0.6, steps=2400)),
]
res = {}
for name, kw in cases:
    t = time.time()
    U, V, bm, cs, core, trace = run(**kw)
    m = metrics(V, bm, cs, core); m["trace_core_bone"] = trace; m["seconds"] = round(time.time() - t, 1); m["params"] = kw
    res[name] = m
    np.savez_compressed(f"vol_{name}.npz", U=U, V=V, bone_mask=bm, cortical_shell=cs)
    print(name, json.dumps({kk: v for kk, v in m.items() if kk != "params"}), flush=True)
json.dump(res, open("sweep_results.json", "w"), indent=1)
