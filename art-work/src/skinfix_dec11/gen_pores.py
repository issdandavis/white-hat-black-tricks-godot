"""Original procedural skin-detail textures (Graphy 2, Dec 11 2026; ours/CC0-compatible, no outside images).
skin_pores_n.png : 512x512 tileable tangent-space normal map (pores + fine micro-creases), OpenGL (+Y) convention.
skin_micro_r.png : 512x512 tileable grey roughness-variation map (pores slightly rougher, 0.5 = no change)."""
import numpy as np
from PIL import Image
import sys, os
N = 512; rng = np.random.default_rng(1211)
out = sys.argv[1] if len(sys.argv) > 1 else "."
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
h = np.zeros((N, N), np.float32)
def splat(cx, cy, r, d):
    global h
    # wrap-around (tileable) gaussian dimple
    dx = (xx - cx + N/2) % N - N/2; dy = (yy - cy + N/2) % N - N/2
    h += -d * np.exp(-(dx*dx + dy*dy) / (2*r*r))
# pores: ~2600 small dimples, jittered grid so spacing is even like real skin
g = 52
for i in range(g):
    for j in range(g):
        cx = (i + rng.uniform(0.1, 0.9)) * N / g; cy = (j + rng.uniform(0.1, 0.9)) * N / g
        if rng.random() < 0.85:
            r = rng.uniform(0.9, 1.9)
            # cheap local splat
            x0, y0 = int(cx), int(cy)
            for ox in range(-5, 6):
                for oy in range(-5, 6):
                    X = (x0 + ox) % N; Y = (y0 + oy) % N
                    dx = x0 + ox - cx; dy = y0 + oy - cy
                    h[Y, X] -= np.exp(-(dx*dx + dy*dy) / (2*r*r)) * 0.9
# micro creases: tileable low-amplitude band noise from summed sines (keeps it tileable)
def tnoise(freqs, amp):
    t = np.zeros((N, N), np.float32)
    for _ in range(freqs):
        kx, ky = rng.integers(-24, 25), rng.integers(-24, 25)
        ph = rng.uniform(0, 2*np.pi)
        t += np.sin(2*np.pi*(kx*xx + ky*yy)/N + ph)
    return t / np.sqrt(freqs) * amp
h += tnoise(60, 0.18)
h += np.abs(tnoise(40, 0.35)) * -0.6   # crease-like ridges
h -= h.mean()
for _ in range(2):   # soften: wrap-around 3x3 box blur
    h = sum(np.roll(np.roll(h, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9.0
# normal from height (wrap)
s = 4.0
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8)).save(os.path.join(out, "skin_pores_n.png"))
r = 0.5 + (-(h - h.min()) / (h.max() - h.min()) + 0.5) * 0.35
Image.fromarray((r * 255).clip(0, 255).astype(np.uint8)).save(os.path.join(out, "skin_micro_r.png"))
print("PORES_OK")
