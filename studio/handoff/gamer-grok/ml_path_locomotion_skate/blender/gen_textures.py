#!/usr/bin/env python3
"""Generate crisp procedural PBR textures (albedo, roughness, normal) for the hero skater & skateboard."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = "/workspace/ml-locomotion-skate/blender/textures"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(42)

def save_rgb(arr, name):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, name))

def save_gray(arr, name):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "L").save(os.path.join(OUT, name))

def height_to_normal(h, strength=2.5):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nx = -dx
    ny = -dy
    nz = np.ones_like(h)
    norm = np.sqrt(nx*nx + ny*ny + nz*nz) + 1e-8
    out = np.stack([(nx/norm)*0.5+0.5, (ny/norm)*0.5+0.5, (nz/norm)*0.5+0.5], axis=-1) * 255.0
    return out

S = 512
yy, xx = np.mgrid[0:S, 0:S]

# 1. Ribbed knit beanie (dark charcoal/black)
rib = np.sin(xx * (2*np.pi / 10.0)) * 0.5 + 0.5
stitch = np.sin(yy * (2*np.pi / 6.0) + (xx % 10) * 0.4) * 0.25 + 0.5
h_beanie = 0.65 * rib + 0.25 * stitch + rng.normal(0, 0.04, (S, S))
col_beanie = np.stack([
    26 + h_beanie * 16,
    28 + h_beanie * 16,
    33 + h_beanie * 18,
], axis=-1)
save_rgb(col_beanie, "beanie_albedo.png")
save_rgb(height_to_normal(h_beanie, 3.2), "beanie_normal.png")

# 2. Work jacket / windbreaker (dark slate/navy canvas twill)
twill = np.sin((xx + yy) * (2*np.pi / 5.0)) * 0.5 + 0.5
weave = np.sin((xx - yy) * (2*np.pi / 5.0)) * 0.25 + 0.5
micro = rng.normal(0, 0.06, (S, S))
h_jacket = 0.5 * twill + 0.3 * weave + micro
col_jacket = np.stack([
    34 + h_jacket * 14,
    40 + h_jacket * 16,
    50 + h_jacket * 18,
], axis=-1)
save_rgb(col_jacket, "jacket_albedo.png")
save_rgb(height_to_normal(h_jacket, 1.8), "jacket_normal.png")

# 3. Heather grey hoodie fleece
n1 = rng.normal(0, 1.0, (S//2, S//2))
n1_img = Image.fromarray(np.clip(n1*40+128, 0, 255).astype(np.uint8)).resize((S, S), Image.BILINEAR)
heather = (np.asarray(n1_img, dtype=np.float32) - 128.0) / 128.0
speck = rng.normal(0, 0.25, (S, S))
h_hoodie = 0.5 + 0.25 * heather + 0.15 * speck
col_hoodie = np.stack([
    138 + heather * 20 + speck * 16,
    141 + heather * 20 + speck * 16,
    146 + heather * 20 + speck * 16,
], axis=-1)
save_rgb(col_hoodie, "hoodie_albedo.png")
save_rgb(height_to_normal(h_hoodie, 1.4), "hoodie_normal.png")

# 4. Baggy grey cargo/sweat pants (slightly darker warm grey cotton twill)
ptwill = np.sin((xx * 1.5 + yy) * (2*np.pi / 6.0)) * 0.5 + 0.5
pnoise = rng.normal(0, 0.08, (S, S))
h_pants = 0.55 * ptwill + 0.25 * heather + pnoise
col_pants = np.stack([
    98 + h_pants * 18,
    100 + h_pants * 18,
    104 + h_pants * 19,
], axis=-1)
save_rgb(col_pants, "pants_albedo.png")
save_rgb(height_to_normal(h_pants, 1.6), "pants_normal.png")

# 5. Skateboard grip tape (coarse dark silicon carbide grit)
grit = rng.uniform(0, 1, (S, S))
sparkle = (rng.uniform(0, 1, (S, S)) > 0.985).astype(np.float32) * 55.0
col_grip = np.stack([
    20 + grit * 14 + sparkle,
    21 + grit * 14 + sparkle,
    24 + grit * 15 + sparkle,
], axis=-1)
save_rgb(col_grip, "grip_albedo.png")
save_rgb(height_to_normal(grit, 3.0), "grip_normal.png")

# 6. Skateboard underside graphic (Harbor End PNW Pine, Sunset & Cyan Wave art)
W, H = 512, 1024
img = Image.new("RGB", (W, H), (22, 30, 42))
draw = ImageDraw.Draw(img)
# Gradient background
for y in range(H):
    t = y / H
    r = int(20 + 28 * (1 - abs(t - 0.5)*2))
    g = int(34 + 52 * (1 - t))
    b = int(58 + 75 * (1 - t*0.6))
    draw.line([(0, y), (W, y)], fill=(r, g, b))
# Sun circle
draw.ellipse([116, 200, 396, 480], fill=(242, 156, 68), outline=(255, 210, 120), width=6)
# Stylized cyan/teal waves
for i, y0 in enumerate([520, 585, 650, 715]):
    pts = []
    for x in range(0, W+16, 16):
        wy = y0 + int(22 * math.sin(x * 0.032 + i * 1.1))
        pts.append((x, wy))
    pts += [(W, H), (0, H)]
    cols = [(32, 168, 215), (24, 126, 178), (18, 88, 138), (14, 52, 86)]
    draw.polygon(pts, fill=cols[i])
# Pine silhouette triangles
for cx, top_y, bw in [(140, 380, 95), (256, 310, 125), (372, 390, 90)]:
    draw.polygon([(cx, top_y), (cx-bw, 560), (cx+bw, 560)], fill=(18, 36, 40))
# Graphic stripes & badge
draw.rectangle([48, 80, W-48, 135], fill=(235, 240, 245))
draw.rectangle([48, H-155, W-48, H-100], fill=(38, 210, 245))
# Subtle wood grain overlay
wood = np.sin(np.linspace(0, 60, W))[None, :] * 6.0
arr = np.asarray(img, dtype=np.float32) + wood[:, :, None]
save_rgb(arr, "deck_graphic.png")

print("Generated all PBR textures in", OUT)
