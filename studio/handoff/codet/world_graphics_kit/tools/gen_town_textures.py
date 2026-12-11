"""Graphy 2 World Graphics Kit: procedural textures for the Main St town shells + micro-path props (Dec 10; ours, original,
no external sources). python3 gen_town_textures.py -> textures/town/*.png (baked into the .glb props, then moved to
props/textures/ by props_build.export) and textures/town_decals/*.png (Godot Decal textures for desire paths)."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "textures", "town"); DEC = os.path.join(HERE, "..", "textures", "town_decals")
os.makedirs(OUT, exist_ok=True); os.makedirs(DEC, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def tile_noise(n, cells, seed):
    r = np.random.default_rng(seed); g = r.random((cells, cells))
    x = np.linspace(0, cells, n, endpoint=False); i0 = np.floor(x).astype(int); f = x - i0; f = f * f * (3 - 2 * f); i1 = (i0 + 1) % cells
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]; b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]
def fbm(n, seed, oct=5, base=4):
    s = np.zeros((n, n)); a = 0.5; t = 0
    for o in range(oct): s += a * tile_noise(n, base * 2 ** o, seed + o); t += a; a *= 0.5
    return s / t
def save(arr, name, d=OUT):
    Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).save(os.path.join(d, name)); print("wrote", name)
def nrm(h, s):
    gy, gx = np.gradient(h); n = np.dstack([-gx * s, gy * s, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * 0.5 + 0.5
N = 512; yy, xx = np.mgrid[0:N, 0:N]; rng = np.random.default_rng(1210)
n1 = fbm(N, 3); fine = fbm(N, 5, 3, 32); grit = rng.random((N, N))

# 1. weathered red brick, running bond. tile = 1.0 m: 15 courses (66.7 mm) x 5 bricks (200 mm)
C, B = 15, 5; ch = N / C; bw = N / B
course = (yy / ch).astype(int); off = (course % 2) * bw / 2
bx = (xx + off) % bw; by = yy % ch
mortar = (np.minimum(bx, bw - bx) < 3.2) | (np.minimum(by, ch - by) < 2.6)
bid = (((xx + off) // bw).astype(int) * 7 + course * 13) % 7
pal = np.array([[0.50, 0.21, 0.15], [0.56, 0.25, 0.17], [0.44, 0.18, 0.14], [0.60, 0.30, 0.21], [0.47, 0.22, 0.17], [0.38, 0.16, 0.13], [0.53, 0.27, 0.20]])
col = pal[bid] * (0.8 + 0.35 * n1[..., None]) * (0.86 + 0.2 * fine[..., None])
efflo = np.clip((fbm(N, 9, 4, 4) - 0.62) * 2.5, 0, 0.3)                 # white salt bloom
col = col * (1 - efflo[..., None]) + np.array([0.70, 0.66, 0.6]) * efflo[..., None]
col[mortar] = np.array([0.55, 0.52, 0.47]) * (0.8 + 0.3 * fine[mortar][:, None])
save(col, "brick_weathered.png")
save(nrm(np.where(mortar, 0.0, 0.7 + 0.3 * fine + 0.05 * grit), 2.2), "brick_weathered_nrm.png")

# 2. painted clapboard (lap siding), boards run along U. tile 1.2 m, 8 boards, faded sage paint with chalking
bh = N / 8; t = (yy % bh) / bh
board_h = 0.25 + 0.75 * t                                                 # lap: each board thicker at the bottom
shadow = np.where(t > 0.93, 0.55, 1.0)
paint = np.array([0.56, 0.62, 0.54]) * (0.88 + 0.16 * n1[..., None]) * shadow[..., None]
peel = np.clip((fbm(N, 17, 5, 8) - 0.66) * 5, 0, 1)
col = paint * (1 - peel[..., None]) + np.array([0.42, 0.36, 0.29]) * (0.8 + 0.3 * fine[..., None]) * peel[..., None]
save(col, "clapboard_paint.png"); save(nrm(board_h * 1.6 + fine * 0.15, 2.4), "clapboard_paint_nrm.png")

# 3. cast concrete (stairs, cheek walls, bands): form-board lines + tie holes + water stains. tile 2 m
form = (np.abs((yy % (N // 4)) - 0) < 2)
ties = np.zeros((N, N), bool)
for cx in (64, 192, 320, 448):
    for cy in (64, 192, 320, 448): ties |= (xx - cx) ** 2 + (yy - cy) ** 2 < 25
stain = np.clip((fbm(N, 23, 5, 4) - 0.5) * 2.0, 0, 1) * np.clip(1.2 - yy / N, 0, 1)
g = 0.55 + 0.08 * n1 + 0.05 * fine + 0.04 * (grit - 0.5)
col = np.dstack([g, g * 0.985, g * 0.955]) * (1 - 0.28 * stain[..., None])
col[form] *= 0.86; col[ties] *= 0.55
save(col, "concrete_cast.png"); save(nrm(-form.astype(float) * 0.4 - ties.astype(float) * 1.0 + fine * 0.3 + grit * 0.08, 2.0), "concrete_cast_nrm.png")

# 4. sidewalk concrete: lighter, broom finish across, scored joints. tile 1.5 m (one joint per tile, both axes)
broom = np.sin(yy * 1.7 + 6 * fine) * 0.5 + 0.5
joint = (xx < 3) | (yy < 3)
g = 0.66 + 0.06 * n1 + 0.03 * broom + 0.03 * (grit - 0.5)
col = np.dstack([g, g * 0.99, g * 0.965]) * (1 - 0.18 * np.clip((fbm(N, 29, 4, 4) - 0.55) * 3, 0, 1))[..., None]
col[joint] *= 0.62
save(col, "sidewalk_concrete.png"); save(nrm(broom * 0.25 - joint.astype(float) * 1.0 + grit * 0.1, 2.0), "sidewalk_concrete_nrm.png")

# 5. patched asphalt (alley / dead-end stub): aggregate, darker crack-seal lines, patch rectangles, oil stains. tile 6 m
agg = (grit > 0.985) * 0.12 + (grit < 0.02) * -0.05
g = 0.17 + 0.05 * n1 + 0.025 * fine + agg
col = np.dstack([g, g, g * 1.02])
im = Image.fromarray(np.clip(col * 255, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for k in range(3):                                                        # patches (slightly darker, newer)
    x0, y0 = rng.integers(20, 380, 2); w, h = rng.integers(60, 130, 2)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(40, 40, 42), outline=(34, 34, 35), width=2)
for k in range(3):                                                        # crack-seal tar lines
    pts = [(rng.uniform(0, N), rng.uniform(0, N))]
    for s in range(6): pts.append((pts[-1][0] + rng.uniform(-60, 60), pts[-1][1] + rng.uniform(-60, 60)))
    d.line(pts, fill=(30, 30, 31), width=2)
for k in range(4):                                                        # oil stains
    x0, y0 = rng.integers(40, 470, 2); r = rng.integers(14, 34)
    d.ellipse([x0 - r, y0 - r * 0.7, x0 + r, y0 + r * 0.7], fill=(36, 35, 36))
im = im.filter(ImageFilter.GaussianBlur(0.7)); im.save(os.path.join(OUT, "asphalt_patched.png")); print("wrote asphalt_patched.png")
a = np.asarray(im).astype(float).mean(2) / 255; save(nrm(a * 1.5 + grit * 0.15, 2.0), "asphalt_patched_nrm.png")

# 6. gravel shoulder: crushed rock, mixed greys/browns
pebble = tile_noise(N, 96, 41); pebble2 = tile_noise(N, 160, 43)
g = 0.38 + 0.25 * (pebble - 0.5) + 0.15 * (pebble2 - 0.5) + 0.05 * n1
tint = np.dstack([g * 1.02, g * 0.98, g * 0.92]); tint *= (0.9 + 0.12 * (grit[..., None] - 0.5))
save(tint, "gravel_shoulder.png"); save(nrm(pebble * 1.4 + pebble2 * 0.8, 3.5), "gravel_shoulder_nrm.png")

# 7. awning canvas: deep green / cream stripes (fabric weave), 512 x 512 = one awning width repeat
st = ((xx // 64) % 2 == 0)
col = np.where(st[..., None], np.array([0.06, 0.24, 0.16]), np.array([0.80, 0.76, 0.64]))
weave = (np.sin(xx * 2.6) * np.sin(yy * 2.6)) * 0.035
col = col * (1 + weave[..., None]) * (0.86 + 0.2 * n1[..., None])
dirt = np.clip(yy / N - 0.55, 0, 1) * 0.5 * fbm(N, 51, 3, 8)
save(col * (1 - dirt[..., None]), "awning_canvas.png")
col2 = np.where(((xx // 64) % 2 == 0)[..., None], np.array([0.42, 0.07, 0.07]), np.array([0.82, 0.78, 0.66])) * (1 + weave[..., None]) * (0.86 + 0.2 * n1[..., None])
save(col2 * (1 - dirt[..., None]), "awning_canvas_red.png")

# 8. shop display window interior (albedo = emission source in Godot): warm-lit back wall, shelves, goods silhouettes, mullions
W, H = 512, 512; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
for y in range(H):
    k = y / H; c = (int(255 * (0.95 - 0.35 * k)), int(255 * (0.74 - 0.30 * k)), int(255 * (0.46 - 0.22 * k))); d.line([(0, y), (W, y)], fill=c)
r2 = np.random.default_rng(7)
for sy in (150, 250, 350):                                                # shelves + goods
    d.rectangle([20, sy, W - 20, sy + 8], fill=(70, 46, 30))
    x = 26
    while x < W - 40:
        w = int(r2.integers(10, 34)); h = int(r2.integers(24, 70)); c = tuple(int(v) for v in r2.integers(40, 170, 3))
        d.rectangle([x, sy - h, x + w, sy], fill=c); x += w + int(r2.integers(2, 9))
d.rectangle([0, 420, W, H], fill=(64, 42, 28))                            # counter / floor
for x0 in (0, 254, 508): d.rectangle([x0, 0, x0 + 6, H], fill=(22, 20, 18))   # mullions
d.rectangle([0, 0, W, 8], fill=(22, 20, 18)); d.rectangle([0, H - 8, W, H], fill=(22, 20, 18))
im = im.filter(ImageFilter.GaussianBlur(1.0)); im.save(os.path.join(OUT, "shop_window.png")); print("wrote shop_window.png")

# 9. upper-floor sash windows atlas 512x512: 4 cells (TL warm lit curtains, TR lit blind, BL dark, BR dim teal TV glow)
im = Image.new("RGB", (512, 512)); d = ImageDraw.Draw(im)
cells = [((0, 0), (250, 196, 128), "curtain"), ((256, 0), (240, 214, 160), "blind"), ((0, 256), (26, 30, 34), "dark"), ((256, 256), (80, 120, 130), "tv")]
for (ox, oy), c, kind in cells:
    for y in range(256):
        k = y / 256; d.line([(ox, oy + y), (ox + 255, oy + y)], fill=tuple(int(v * (1.0 - 0.35 * k)) for v in c))
    if kind == "curtain":
        d.rectangle([ox + 8, oy + 8, ox + 70, oy + 248], fill=(150, 60, 40)); d.rectangle([ox + 186, oy + 8, ox + 248, oy + 248], fill=(150, 60, 40))
    if kind == "blind":
        for y in range(oy + 8, oy + 130, 8): d.line([(ox + 8, y), (ox + 248, y)], fill=(200, 176, 128), width=3)
    if kind == "dark":
        d.rectangle([ox + 40, oy + 60, ox + 200, oy + 200], fill=(18, 20, 24))
    d.rectangle([ox, oy, ox + 255, oy + 255], outline=(232, 228, 214), width=10)      # white-painted sash frame
    d.rectangle([ox, oy + 122, ox + 255, oy + 134], fill=(232, 228, 214))             # meeting rail
    d.line([(ox + 128, oy), (ox + 128, oy + 255)], fill=(232, 228, 214), width=6)
im.save(os.path.join(OUT, "sash_windows.png")); print("wrote sash_windows.png")

# 10. sign boards atlas 1024x512: 4 painted signs (rows), our own business names
im = Image.new("RGB", (1024, 512), (20, 20, 20)); d = ImageDraw.Draw(im)
signs = [("HARBOR END BOOKS", (26, 52, 40), (226, 196, 120), FS), ("TIDELINE COFFEE", (240, 232, 210), (90, 40, 26), FS),
         ("SUDS & SPIN LAUNDRY", (40, 70, 110), (240, 240, 232), FB), ("NORTH FLATS SUPPLY", (196, 150, 30), (24, 22, 20), FB)]
for i, (txt, bg, fg, ff) in enumerate(signs):
    y0 = i * 128; d.rectangle([0, y0, 1023, y0 + 127], fill=bg); d.rectangle([6, y0 + 6, 1017, y0 + 121], outline=fg, width=5)
    f = ImageFont.truetype(ff, 64); w = d.textlength(txt, font=f)
    if w > 960: f = ImageFont.truetype(ff, int(64 * 960 / w)); w = d.textlength(txt, font=f)
    d.text(((1024 - w) / 2, y0 + 64), txt, font=f, fill=fg, anchor="lm")
a = np.asarray(im).astype(float) / 255 * (0.88 + 0.16 * fbm(1024, 61, 3, 8)[:512, :, None])
save(a, "sign_boards.png")

# 11. road signage atlas 512x512: TL yellow/black chevron stripes (barricade rails), TR DEAD END diamond, BL NO OUTLET plate,
#     BR yellow tactile warning domes
im = Image.new("RGB", (512, 512), (240, 240, 236)); d = ImageDraw.Draw(im)
for k in range(-4, 8):                                                    # 45 deg stripes in TL cell, 2 periods per cell
    x = k * 128; d.polygon([(x, 0), (x + 64, 0), (x + 64 - 256, 256), (x - 256, 256)], fill=(20, 20, 20))
    d.polygon([(x + 64, 0), (x + 128, 0), (x + 128 - 256, 256), (x + 64 - 256, 256)], fill=(236, 186, 20))
d.rectangle([256, 0, 511, 255], fill=(240, 240, 236))
d.polygon([(384, 8), (504, 128), (384, 248), (264, 128)], fill=(236, 186, 20), outline=(15, 15, 15))
d.polygon([(384, 18), (494, 128), (384, 238), (274, 128)], outline=(15, 15, 15)); d.polygon([(384, 22), (490, 128), (384, 234), (278, 128)], outline=(15, 15, 15))
f = ImageFont.truetype(FB, 34); d.text((384, 108), "DEAD", font=f, fill=(15, 15, 15), anchor="mm"); d.text((384, 150), "END", font=f, fill=(15, 15, 15), anchor="mm")
d.rectangle([0, 256, 255, 511], fill=(236, 186, 20)); d.rectangle([8, 300, 247, 468], outline=(15, 15, 15), width=6)
f2 = ImageFont.truetype(FB, 44); d.text((128, 352), "NO", font=f2, fill=(15, 15, 15), anchor="mm"); d.text((128, 414), "OUTLET", font=f2, fill=(15, 15, 15), anchor="mm")
d.rectangle([256, 256, 511, 511], fill=(206, 158, 22))
for i in range(8):
    for j in range(8):
        cx, cy = 272 + i * 31, 272 + j * 31; d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(232, 182, 34)); d.ellipse([cx - 5, cy - 7, cx + 3, cy - 1], fill=(250, 214, 90))
im.save(os.path.join(OUT, "road_signs.png")); print("wrote road_signs.png")

# 12. decals (Godot Decal, RGBA): packed-dirt desire path, 256 x 1024 (path runs along V), feathered ragged edges
W, H = 256, 1024
u = np.linspace(-1, 1, W)[None, :].repeat(H, 0); v = np.linspace(0, 1, H)[:, None].repeat(W, 1)
wob = (tile_noise(1024, 12, 71)[:, :1] - 0.5) * 0.35                       # path meanders a bit inside the decal
edge = np.abs(u - wob) + (tile_noise(1024, 48, 73)[:, :W] - 0.5) * 0.35
alpha = np.clip((0.82 - edge) * 3.2, 0, 1) * np.clip(np.minimum(v, 1 - v) * 14, 0, 1)
tex = fbm(1024, 75, 5, 8)[:, :W]; pb = tile_noise(1024, 200, 77)[:, :W]
col = np.dstack([0.34 + 0.12 * tex, 0.27 + 0.1 * tex, 0.19 + 0.08 * tex]) * (0.85 + 0.25 * (pb[..., None] > 0.82))
rut = np.exp(-((np.abs(u - wob) - 0.22) / 0.08) ** 2) * 0.18                  # two worn foot lines
col *= (1 - rut[..., None])
rgba = np.dstack([col, alpha]); save(rgba, "dirt_path_decal.png", DEC)
# gravel wash decal (curb end / shoulder blend), 512 x 512 radial
u2, v2 = np.meshgrid(np.linspace(-1, 1, 512), np.linspace(-1, 1, 512)); rr = np.sqrt(u2 ** 2 + v2 ** 2) + (fbm(512, 81, 4, 8) - 0.5) * 0.5
al = np.clip((0.9 - rr) * 3, 0, 1); gg = 0.42 + 0.22 * (tile_noise(512, 90, 83) - 0.5)
save(np.dstack([gg, gg * 0.97, gg * 0.9, al]), "gravel_wash_decal.png", DEC)
