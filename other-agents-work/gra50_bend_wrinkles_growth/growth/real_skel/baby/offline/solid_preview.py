"""offline solid-ish preview: dense barycentric sampling of triangles (faces exported from bp3d_skeleton.blend) + z-buffer."""
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'np_stage.py')) else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.abspath(__file__)) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'np_stage.py')) else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from np_stage import *
exec(open(os.environ.get('BG', 'baby_growth.py')).read())
FD = np.load('offline/bp3d_faces.npz')

def dense(name, V, n=int(os.environ.get("DENS", "6"))):
    fid = name.split('|', 1)[0]
    F = FD[fid]
    if len(F) == 0: return V
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    pts = [V]
    rng = np.random.default_rng(0)
    k = n
    for i in range(k + 1):
        for j in range(k + 1 - i):
            a, b, c = i / k, j / k, 1 - (i + j) / k
            pts.append(a * A + b * B + c * C)
    return np.vstack(pts)

def splat(stage, view, size=(420, 640), solid=True):
    W, Hh = size
    names = list(stage)
    allp = np.vstack([dense(n, stage[n]) if solid else stage[n] for n in names])
    if view == 'front': u, v, d = allp[:, 0], allp[:, 2], -allp[:, 1]
    else: u, v, d = -allp[:, 1], allp[:, 2], -allp[:, 0]
    cu = 0.5 * (u.min() + u.max()); span = max(v.max() - v.min(), (u.max() - u.min()) * Hh / W) * 1.10
    v0 = 0.5 * (v.min() + v.max()) - 0.5 * span
    sc = Hh / span
    x = (W / 2 + (u - cu) * sc).astype(int); y = (Hh - 1 - (v - v0) * sc).astype(int)
    dn = (d - d.min()) / (np.ptp(d) + 1e-9)
    zb = np.full((Hh, W), -1e9)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < Hh)
    np.maximum.at(zb, (y[ok], x[ok]), dn[ok])
    m = zb > -1e8
    # simple shading from depth + local slope
    z = np.where(m, zb, np.nan)
    gy, gx = np.gradient(np.nan_to_num(z, nan=0.0))
    sh = 150 + 80 * zb - 900 * (gx * 0.6 + gy * 0.6)
    sh = np.clip(sh, 40, 250).astype(np.uint8)
    A = np.zeros((Hh, W, 3), np.uint8); A[:] = (60, 64, 72)
    A[m] = np.stack([sh[m], (sh[m] * 0.95).astype(np.uint8), (sh[m] * 0.82).astype(np.uint8)], 1)
    return Image.fromarray(A)

if __name__ == '__main__':
    ages = [float(a) for a in os.environ.get('AGES', '-0.5,0,0.75,1.5').split(',')]
    tiles = []
    for a in ages:
        st, s_, H = stage_np(N, a)
        before = {k: v.copy() for k, v in st.items()}
        if os.environ.get('BABY', '1') == '1':
            inf = morph_skull(st, a); pi = pose_baby(st, a)
            print(a, {k: round(float(v), 3) for k, v in inf.items()}, pi, {k: round(v, 3) for k, v in measure(st).items()})
        tiles += [splat(before, 'front'), splat(st, 'front'), splat(st, 'side')]
    W = sum(t.width for t in tiles)
    S = Image.new('RGB', (W, tiles[0].height), (0, 0, 0)); x = 0
    for t in tiles: S.paste(t, (x, 0)); x += t.width
    S.save(os.environ.get('OUTP', 'offline/preview.png'))
