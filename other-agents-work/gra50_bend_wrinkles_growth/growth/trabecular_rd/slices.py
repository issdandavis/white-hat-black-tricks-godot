import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
cases = [("asis_dt1_k0.060", "as pasted, dt=1 (mask-fixed)"),
         ("dt0.5_k0.060", "dt=0.5, k=0.060, 600 steps"),
         ("dt0.5_k0.058", "dt=0.5, k=0.058, 600"),
         ("dt0.5_k0.062", "dt=0.5, k=0.062, 600"),
         ("dt0.5_k0.060_2400", "dt=0.5, k=0.060, 2400"),
         ("dt0.5_k0.058_2400", "dt=0.5, k=0.058, 2400"),
         ("dt0.5_k0.062_2400", "dt=0.5, k=0.062, 2400"),
         ("dt0.5_iso_k0.060_2400", "isotropic kernel, dt=0.5, 2400"),
         ("dt0.5_strong_k0.060_2400", "strong Z kernel 2.5/0.6, 2400")]
fig, axs = plt.subplots(len(cases), 4, figsize=(13, 3.4*len(cases)))
for i, (name, title) in enumerate(cases):
    d = np.load(f"vol_{name}.npz"); V = d["V"]; bm = d["bone_mask"]
    Vd = np.nan_to_num(V, nan=-0.1)
    b = (V > 0.25).astype(float)
    lon_V = Vd[:, 32, :].T   # Z horizontal? keep Z vertical: rows = Z
    panels = [(Vd[:, 32, :], "V, longitudinal cut (Z up)", "magma", -0.1, 0.9),
              (b[:, 32, :], "bone voxels, longitudinal", "gray_r", 0, 1),
              (Vd[40, :, :], "V, cross-section z=40", "magma", -0.1, 0.9),
              (b[40, :, :], "bone voxels, cross-section z=40", "gray_r", 0, 1)]
    for j, (img, lab, cm, lo, hi) in enumerate(panels):
        ax = axs[i, j]
        ax.imshow(img, cmap=cm, vmin=lo, vmax=hi, origin="lower", interpolation="nearest")
        ax.set_title((title + "\n" if j == 0 else "") + lab, fontsize=8)
        ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.savefig("slice_sheet.png", dpi=110)
print("ok")
