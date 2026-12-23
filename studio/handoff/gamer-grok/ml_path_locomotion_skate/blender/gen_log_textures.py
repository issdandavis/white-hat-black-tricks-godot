#!/usr/bin/env python3
"""Procedural PBR cedar/fir bark + cut-end wood-ring textures (original, generated)."""
import os
import numpy as np
from PIL import Image

OUT = "/workspace/ml-locomotion-skate/assets/textures"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(717)
S = 1024

def save_rgb(a, n):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, n))

def save_gray(a, n):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L").save(os.path.join(OUT, n))

def h2n(h, strength):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nx, ny, nz = -dx, -dy, np.ones_like(h)
    nm = np.sqrt(nx*nx + ny*ny + nz*nz)
    return np.stack([nx/nm*0.5+0.5, ny/nm*0.5+0.5, nz/nm*0.5+0.5], -1) * 255.0

def smooth_noise(cells, S):
    n = rng.normal(0, 1, (cells, cells))
    im = Image.fromarray(np.clip(n*40 + 128, 0, 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)
    a = (np.asarray(im, np.float32) - 128) / 40.0
    return a

# Bark: vertical fibrous ridges (U wraps around log, V along log -> ridges run along V)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
u = xx / S
v = yy / S
warp = smooth_noise(12, S) * 0.035 + smooth_noise(40, S) * 0.012
fib = np.sin((u + warp) * 2*np.pi * 46.0)
fib = np.sign(fib) * np.abs(fib) ** 0.6
furrow = -np.clip(-fib, 0, 1) ** 2
plates = smooth_noise(24, S)
fine = smooth_noise(160, S) * 0.5 + rng.normal(0, 0.25, (S, S))
streak = np.sin((v * 2*np.pi * 3.0) + smooth_noise(8, S) * 2.0) * 0.08
h = 0.55 + 0.22 * fib + 0.12 * plates + 0.06 * fine + streak + 0.12 * furrow
h = np.clip(h, 0, 1)
# Cedar: reddish brown with grey weathered ridges
base = np.stack([
    92 + h * 78 + plates * 10,
    58 + h * 50 + plates * 7,
    38 + h * 32 + plates * 5,
], -1)
grey = np.clip(plates * 0.5 + 0.25, 0, 1) * np.clip(fib, 0, 1)
base = base * (1 - 0.35 * grey[..., None]) + np.array([128, 118, 104]) * (0.35 * grey[..., None])
save_rgb(base, "log_bark_albedo.png")
save_rgb(h2n(h, 5.0), "log_bark_normal.png")
save_gray(200 - h * 70, "log_bark_roughness.png")

# Cut end: concentric rings + radial cracks
E = 512
ey, ex = np.mgrid[0:E, 0:E].astype(np.float32)
cx = (ex - E/2) / (E/2)
cy = (ey - E/2) / (E/2)
r = np.sqrt(cx*cx + cy*cy)
ang = np.arctan2(cy, cx)
ring_w = 0.052
rings = np.sin((r / ring_w) * 2*np.pi + smooth_noise(6, E) * 0.8)
late = np.clip(rings, 0, 1) ** 3
grain = rng.normal(0, 0.05, (E, E))
cracks = np.clip(np.cos(ang * 3.0 + 0.4) - 0.985, 0, 1) * 40 * (r < 0.8)
end = np.stack([
    196 - late * 70 - cracks * 3 + grain * 30,
    150 - late * 62 - cracks * 3 + grain * 22,
    100 - late * 48 - cracks * 2 + grain * 16,
], -1)
# darker sapwood rim + bark rim
rim = np.clip((r - 0.86) / 0.06, 0, 1)
end = end * (1 - rim[..., None]) + np.array([150, 112, 74]) * rim[..., None]
barkrim = np.clip((r - 0.94) / 0.04, 0, 1)
end = end * (1 - barkrim[..., None]) + np.array([78, 50, 34]) * barkrim[..., None]
save_rgb(end, "log_endgrain_albedo.png")
print("textures ok")
