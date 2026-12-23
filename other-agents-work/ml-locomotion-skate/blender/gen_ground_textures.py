#!/usr/bin/env python3
"""Generate crisp PBR ground textures for Godot: wet asphalt & bumpy cobblestone."""
import os, math
import numpy as np
from PIL import Image

OUT = "/workspace/ml-locomotion-skate/assets/textures"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(108)
S = 512
yy, xx = np.mgrid[0:S, 0:S]

def save_rgb(arr, name):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, name))

def height_to_normal(h, strength=3.0):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nx, ny, nz = -dx, -dy, np.ones_like(h)
    norm = np.sqrt(nx*nx + ny*ny + nz*nz) + 1e-8
    return np.stack([(nx/norm)*0.5+0.5, (ny/norm)*0.5+0.5, (nz/norm)*0.5+0.5], axis=-1) * 255.0

# 1. Wet Harbor End Asphalt
agg = rng.normal(0, 1.0, (S, S))
coarse = np.asarray(Image.fromarray(np.clip(rng.normal(128, 35, (64, 64)), 0, 255).astype(np.uint8)).resize((S, S), Image.BILINEAR), dtype=np.float32) / 255.0
puddle = np.clip((coarse - 0.52) * 3.5, 0.0, 1.0)
h_asp = 0.5 + 0.18 * agg * (1.0 - 0.7 * puddle) + 0.25 * coarse
col_asp = np.stack([
    46 + h_asp * 18 - puddle * 14,
    50 + h_asp * 19 - puddle * 12,
    56 + h_asp * 21 - puddle * 8,
], axis=-1)
save_rgb(col_asp, "wet_asphalt_albedo.png")
save_rgb(height_to_normal(h_asp, 2.2), "wet_asphalt_normal.png")

# 2. Bumpy Cobblestone / Mossy Ridge
rows = 12
cols = 8
row_h = S / rows
col_w = S / cols
ry = (yy / row_h).astype(np.int32)
shift = (ry % 2) * (col_w * 0.5)
fx = ((xx + shift) % col_w) / col_w
fy = (yy % row_h) / row_h
# Rounded cobble stone height
dx = np.minimum(fx, 1.0 - fx)
dy = np.minimum(fy, 1.0 - fy)
edge = np.minimum(dx * 2.2, dy * 2.2)
stone = np.clip(edge * 3.2, 0.0, 1.0) ** 0.55
# Per-stone color variation
cid = ((xx + shift) // col_w).astype(np.int32) * 31 + ry * 17
svar = ((np.sin(cid * 12.9898) * 43758.5453) % 1.0)
moss = (1.0 - stone) * np.clip(coarse * 1.4, 0.0, 1.0)
grain = rng.normal(0, 0.04, (S, S))
col_cob = np.stack([
    78 + stone * (38 + svar * 26) - moss * 34 + grain * 18,
    76 + stone * (34 + svar * 22) + moss * 18 + grain * 18,
    72 + stone * (30 + svar * 18) - moss * 26 + grain * 18,
], axis=-1)
save_rgb(col_cob, "bumpy_cobble_albedo.png")
save_rgb(height_to_normal(stone + grain * 0.3, 4.5), "bumpy_cobble_normal.png")
print("Generated ground PBR textures in", OUT)
