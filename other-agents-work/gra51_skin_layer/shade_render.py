"""Simple shaded orthographic view (PIL z-buffer). usage: shade_render.py solved.npz cloth out.png [azim_deg] [zoom_center x y z R]"""
import numpy as np, sys
from PIL import Image
f, cloth, out = sys.argv[1], sys.argv[2], sys.argv[3]
az = np.radians(float(sys.argv[4]) if len(sys.argv) > 4 else 0.0)
Z = np.load(f)
V = Z['V']; T = Z['T']
C0 = Z[cloth + '_C0']; C1 = Z[cloth + '_C']; TC = Z[cloth + '_TC']
if len(C0) != len(C1):
    C0 = Z[cloth + '_origC']
ca, sa = np.cos(az), np.sin(az)
def view(P):
    x = P[:, 0] * ca - P[:, 1] * sa; y = P[:, 0] * sa + P[:, 1] * ca
    return np.stack([x, P[:, 2], y], 1)  # screen x, screen y(up), depth
if len(sys.argv) > 8:
    ctr = np.array([float(v) for v in sys.argv[5:8]]); R = float(sys.argv[8])
else:
    ctr = np.array([0, 0, 1.0]); R = 0.45
Wc = view(ctr[None])[0]
S = 900
def px(Q):
    return np.stack([(Q[:, 0] - Wc[0]) / (2 * R) * S + S / 2, S / 2 - (Q[:, 1] - Wc[1]) / (2 * R) * S], 1)
img = np.ones((S, S, 3), np.float32)
zb = np.full((S, S), -1e9)
light = np.array([0.3, 0.5, 0.8]); light /= np.linalg.norm(light)
def draw(Pp, TT, color):
    Q = view(Pp); XY = px(Q)
    for t in TT:
        p = XY[t]; z = Q[t, 2]
        n = np.cross(Q[t[1]] - Q[t[0]], Q[t[2]] - Q[t[0]])
        ln = np.linalg.norm(n)
        if ln < 1e-15: continue
        n /= ln
        # lighting in view space: normal z component is toward viewer? use world normal instead
        sh = 0.35 + 0.65 * abs(n @ np.array([light[0], light[2], light[1]]))
        x0 = max(int(p[:, 0].min()), 0); x1 = min(int(p[:, 0].max()) + 1, S - 1)
        y0 = max(int(p[:, 1].min()), 0); y1 = min(int(p[:, 1].max()) + 1, S - 1)
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
        if abs(d) < 1e-12: continue
        a = ((p[1, 1] - p[2, 1]) * (xs - p[2, 0]) + (p[2, 0] - p[1, 0]) * (ys - p[2, 1])) / d
        b = ((p[2, 1] - p[0, 1]) * (xs - p[2, 0]) + (p[0, 0] - p[2, 0]) * (ys - p[2, 1])) / d
        c = 1 - a - b
        m = (a >= 0) & (b >= 0) & (c >= 0)
        zz = a * z[0] + b * z[1] + c * z[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        upd = m & (zz > sub)
        sub[upd] = zz[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = np.array(color) * sh
draw(V, T, (0.85, 0.65, 0.5))
draw(C1, TC, (0.35, 0.45, 0.8))
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out)
print('saved', out)
