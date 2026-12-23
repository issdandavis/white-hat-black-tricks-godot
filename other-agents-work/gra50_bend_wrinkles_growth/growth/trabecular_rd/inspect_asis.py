import numpy as np
d = np.load("run_asis.npz")
U, V, b, bm, cs = d["U"], d["V"], d["bone_voxels"], d["bone_mask"], d["cortical_shell"]
for name, a in [("U", U), ("V", V)]:
    print(name, "nan", np.isnan(a).sum(), "inf", np.isinf(a).sum(), "finite min/max", np.nanmin(a[np.isfinite(a)]) if np.isfinite(a).any() else None, np.nanmax(a[np.isfinite(a)]) if np.isfinite(a).any() else None)
interior = bm & ~cs
print("shell voxels", cs.sum(), "interior", interior.sum(), "outside", (~bm).sum())
print("binary: shell bone frac", b[cs].mean(), "interior bone frac", b[interior].mean(), "outside bone frac", b[~bm].mean())
print("V interior unique sample", np.unique(np.round(V[interior],3))[:20], "...", np.unique(np.round(V[interior],3))[-5:])
print("porosity as script (incl shell)", 1 - b[bm].mean())
print("porosity over interior only", 1 - b[interior].mean())
# where are nans
nanmask = np.isnan(V)
print("nan in interior", nanmask[interior].sum(), "shell", nanmask[cs].sum())
