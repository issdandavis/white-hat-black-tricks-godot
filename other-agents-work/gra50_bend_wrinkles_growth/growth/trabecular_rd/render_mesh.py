import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from skimage.measure import marching_cubes

def mesh_of(V, cut=False):
    Vf = np.nan_to_num(V, nan=0.0).copy()
    if cut: Vf[:, :, 33:] = 0.0   # remove half (x > centre) to look inside
    v, f, _, _ = marching_cubes(np.pad(Vf, 1), level=0.25)
    return trimesh.Trimesh(v - 1, f, process=False)

cases = [("asis_dt1_k0.060", "As pasted (dt=1): interior NaN,\nonly forced cortical wall"),
         ("dt0.5_k0.060", "dt=0.5, k=0.060, 600 steps:\nwall + blob near top end"),
         ("dt0.5_k0.060_2400", "dt=0.5, k=0.060, 2400 steps:\nvertical tubes"),
         ("dt0.5_k0.058_2400", "dt=0.5, k=0.058, 2400 steps:\nthicker vertical tubes"),
         ("dt0.5_k0.062_2400", "dt=0.5, k=0.062, 2400 steps:\nthin vertical tubes"),
         ("probe_dt0.5_2400_blocks_seed_no_clamp", "Block seeds, no shell clamp:\nworms, no cortical wall")]
fig = plt.figure(figsize=(18, 11))
for i, (n, t) in enumerate(cases):
    fn = f"vol_{n}.npz" if not n.startswith("probe") else f"{n}.npz"
    V = np.load(fn)["V"]
    for j, cut in enumerate([False, True]):
        m = mesh_of(V, cut)
        ax = fig.add_subplot(2, len(cases), j*len(cases) + i + 1, projection="3d")
        tri = m.vertices[m.faces][:, :, [2, 1, 0]]
        nrm = m.face_normals[:, [2, 1, 0]]
        light = np.array([0.8, -0.3, 0.5]) if cut else np.array([0.4, -0.7, 0.6]); light /= np.linalg.norm(light)
        sh = np.clip(np.abs(nrm @ light), 0, 1) * 0.65 + 0.35
        cols = np.c_[0.93*sh, 0.87*sh, 0.72*sh, np.ones_like(sh)]
        ax.add_collection3d(Poly3DCollection(tri, facecolors=cols, edgecolors="none"))
        ax.set_xlim(0, 64); ax.set_ylim(0, 64); ax.set_zlim(0, 80)
        ax.view_init(elev=12, azim=0) if cut else ax.view_init(elev=18, azim=-60)
        ax.set_box_aspect((64, 64, 80)); ax.set_axis_off()
        ax.set_title(t if j == 0 else "cut open, looking into the cut face", fontsize=9)
plt.tight_layout(); plt.savefig("mesh_render.png", dpi=100)
print("ok")
