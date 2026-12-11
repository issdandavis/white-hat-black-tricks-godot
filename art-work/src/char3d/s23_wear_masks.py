"""Wear masks for Jules's default kit (rasterised into each material's UV space from rest-pose regions).
python3 src/char3d/s23_wear_masks.py   (after s22_wear_dump.py). Output: characters/3d/textures/wear/*.png (linear data, 1024).
Rest pose: Blender metres, front = -Y, his left = +X, up = +Z. Channel meaning is in characters/3d/textures/wear/WEAR_SHADER_NOTE.md."""
import numpy as np, os
from PIL import Image, ImageFilter
ART = "/workspace/college-hacker-game/art-work"; SRC = f"{ART}/src/char3d/_wear"; OUT = f"{ART}/characters/3d/textures/wear"
os.makedirs(OUT, exist_ok=True); RES = 1024
rng = np.random.default_rng(7)
def vnoise(p, f, seed=0):
    """cheap 3D value noise on positions p[...,3] at frequency f (cycles/m)."""
    g = np.random.default_rng(seed).random((64, 64, 64)).astype(np.float32)
    q = p * f; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[..., 0] if dx else 1 - t[..., 0]) * (t[..., 1] if dy else 1 - t[..., 1]) * (t[..., 2] if dz else 1 - t[..., 2])
                out = out + w * g[(i[..., 0] + dx) % 64, (i[..., 1] + dy) % 64, (i[..., 2] + dz) % 64]
    return out
def fbm(p, f, seed=0): return 0.5 * vnoise(p, f, seed) + 0.3 * vnoise(p, f * 2.1, seed + 1) + 0.2 * vnoise(p, f * 4.3, seed + 2)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def raster(name, fn):
    """fn(pos[...,3], nrm[...,3]) -> [...,4] mask values in 0..1, evaluated per texel at interpolated rest position."""
    d = np.load(f"{SRC}/{name}.npz"); uv, P, Nn = d["uv"], d["pos"], d["nrm"]
    img = np.zeros((RES, RES, 4), np.float32); cov = np.zeros((RES, RES), bool)
    for t in range(len(uv)):
        a, b, c = uv[t] * RES; a[1], b[1], c[1] = RES - a[1], RES - b[1], RES - c[1]
        x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0])))), int(min(RES - 1, np.ceil(max(a[0], b[0], c[0]))))
        y0, y1 = int(max(0, np.floor(min(a[1], b[1], c[1])))), int(min(RES - 1, np.ceil(max(a[1], b[1], c[1]))))
        if x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12: continue
        w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / den
        w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / den; w2 = 1 - w0 - w1
        m = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        if not m.any(): continue
        W = np.stack([w0[m], w1[m], w2[m]], -1)
        p = W @ P[t]; n = W @ Nn[t]
        img[Y[m].astype(int), X[m].astype(int)] = fn(p, n); cov[Y[m].astype(int), X[m].astype(int)] = True
    # dilate 8 px into empty space so mip/seams do not bleed black
    for _ in range(8):
        acc = np.zeros_like(img); cnt = np.zeros(cov.shape, np.float32)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(np.roll(img * cov[..., None], dy, 0), dx, 1); cnt += np.roll(np.roll(cov, dy, 0), dx, 1)
        new = (~cov) & (cnt > 0); img[new] = acc[new] / cnt[new][:, None]; cov |= new
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA").save(f"{OUT}/{name.lower()}_wear_mask.png"); print("MASK", name)

def shoes(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    toe = ss(-0.12, -0.19, y) * ss(0.12, 0.05, z) * np.clip(0.35 + fbm(p, 60, 3) * 1.1, 0, 1) ** 1.6
    r = toe * (x < 0); g = toe * (x > 0)                      # R right toe (Rebel 1), G left toe (Rebel 2)
    rub = np.zeros_like(x)                                     # B unused: shoe UVs are a top-down projection, so a height band cannot be masked (Rule 'wiped' is a global tint in the shader)
    dust = np.clip(fbm(p, 25, 5) * 1.4 - 0.3, 0, 1) * (0.4 + 0.6 * ss(0.10, 0.03, z))   # A dust (Rebel 3, Rule clears it)
    return np.stack([r, g, rub, dust], -1)
def jeans(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    hem = ss(0.19, 0.115, z)
    dirt = hem * np.clip(0.3 + fbm(p, 40, 11) * 1.2, 0, 1)                                  # R dirt line (Rebel 3)
    ang = np.arctan2(y, x - np.sign(x) * 0.12)
    uneven = ss(0.16, 0.11, z) * (0.5 + 0.5 * np.sin(ang * 3 + np.sign(x) * 1.3)) * np.clip(fbm(p, 30, 13) * 1.5, 0, 1)  # G hem fray/uneven (Rebel 2)
    knee = ss(0.07, 0.0, np.abs(z - 0.52)) * ss(-0.02, -0.08, y) * np.clip(fbm(p, 35, 17) * 1.3 - 0.2, 0, 1)        # B knee scuff (Rebel 3, light)
    return np.stack([dirt, uneven, knee, np.ones_like(x)], -1)
def hoodie(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    ax = np.abs(x)
    arm = ss(0.30, 0.31, ax) * (z > 1.05)
    t = np.clip((ax - 0.30) / (0.477 - 0.30), 0, 1) * arm                                    # R forearm coordinate 0 (elbow) .. 1 (cuff)
    cuff = ss(0.44, 0.47, ax) * arm                                                           # G cuff band (Cold: stretched / lighter)
    zipz = ss(0.03, 0.0, np.abs(x)) * ss(-0.05, -0.12, y) * ss(1.20, 1.25, z) * ss(1.58, 1.54, z)
    zipc = np.zeros_like(x)                                    # B unused: hoodie UVs project front and back onto the same texels, so a front-only zip cannot be masked (zip steps = mesh toggle)
    pill = np.clip(fbm(p, 50, 23) * 1.4 - 0.25, 0, 1) * (0.5 + 0.5 * arm)                     # A pilling/lint (Rebel 3 subtle)
    return np.stack([t, cuff, zipc, pill], -1)
def cap(p, n):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    sweat = ss(1.70, 1.68, z) * np.clip(fbm(p, 40, 29) * 1.3, 0, 1)                         # R sweatband line (Rebel 3)
    fade = ss(1.74, 1.81, z) * np.clip(fbm(p, 12, 31), 0, 1)                                 # G sun fade on crown (Rebel 2)
    return np.stack([sweat, fade, np.zeros_like(x), np.ones_like(x)], -1)
for nm, f in (("Jules_Shoes", shoes), ("Jules_Jeans", jeans), ("Jules_Hoodie", hoodie), ("Jules_Cap", cap)): raster(nm, f)
