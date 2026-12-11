"""Graphy 2 World Graphics Kit: procedural textures for the district props (ours, original; no external sources).
python3 gen_district_textures.py  -> textures/district/*.png (512 px, tileable where it matters)"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures", "district"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1209)

def tile_noise(n, cells, seed):
    r = np.random.default_rng(seed); g = r.random((cells, cells))
    x = np.linspace(0, cells, n, endpoint=False); i0 = np.floor(x).astype(int); f = x - i0; f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]
    b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]
def fbm(n, seed, oct=5, base=4):
    s = np.zeros((n, n)); a = 0.5; t = 0
    for o in range(oct): s += a * tile_noise(n, base * 2 ** o, seed + o); t += a; a *= 0.5
    return s / t
def save(arr, name):
    Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name)); print("wrote", name)
def normal_from_height(h, strength):
    gy, gx = np.gradient(h); n = np.dstack([-gx * strength, gy * strength, np.ones_like(h)])   # OpenGL (+Y up)
    n /= np.linalg.norm(n, axis=2, keepdims=True); return n * 0.5 + 0.5

N = 512
# 1. warm sandstone ashlar blocks (campus): 4 courses x 2 blocks per tile, running bond
n = fbm(N, 11); fine = fbm(N, 21, 3, 32)
yy, xx = np.mgrid[0:N, 0:N]
course = yy // (N // 4); off = (course % 2) * (N // 4)
bx = ((xx + off) % (N // 2)); by = yy % (N // 4)
mortar = (np.minimum(bx, N // 2 - bx) < 4) | (np.minimum(by, N // 4 - by) < 4)
blockid = (((xx + off) // (N // 2)) * 7 + course * 13) % 5
tint = np.array([[0.80, 0.62, 0.44], [0.76, 0.56, 0.40], [0.84, 0.67, 0.48], [0.72, 0.54, 0.40], [0.79, 0.60, 0.43]])[blockid]
col = tint * (0.82 + 0.3 * n[..., None]) * (0.92 + 0.12 * fine[..., None])
col[mortar] = np.array([0.62, 0.58, 0.52]) * (0.9 + 0.15 * fine[mortar][:, None])
save(col, "sandstone_ashlar.png")
h = np.where(mortar, 0.0, 0.6 + 0.4 * fine); save(normal_from_height(h, 2.5), "sandstone_ashlar_nrm.png")

# 2. corrugated painted steel (industrial): faded teal-grey paint, vertical ribs, rust run-off streaks
rib = 0.5 + 0.5 * np.sin(xx / N * 2 * math.pi * 16)
streak = fbm(N, 31, 4, 4); runs = tile_noise(N, 64, 41)[0:1, :].repeat(N, 0)
rust_mask = np.clip((runs - 0.55) * 3.0, 0, 1) * np.clip(1.15 - yy / N * 1.3, 0, 1) + np.clip((streak - 0.62) * 4, 0, 1)
rust_mask = np.clip(rust_mask * (0.6 + 0.6 * fine), 0, 1)
paint = np.array([0.42, 0.50, 0.49]) * (0.85 + 0.2 * n[..., None]) * (0.9 + 0.12 * rib[..., None])
rust = np.array([0.42, 0.22, 0.10]) * (0.8 + 0.4 * fine[..., None])
save(paint * (1 - rust_mask[..., None]) + rust * rust_mask[..., None], "corrugated_paint.png")
save(normal_from_height(rib * 3.0, 1.2), "corrugated_paint_nrm.png")

# 3. weathered boardwalk / cedar grain (wetland, shed trim): planks run along V
grain = tile_noise(N, 8, 51)[:, :1].repeat(N, 1).T * 0.0
g2 = np.sin((xx / N * 6 + 0.25 * fbm(N, 61, 3, 4)) * 2 * math.pi * 6) * 0.5 + 0.5
plank = (xx // (N // 4)); gap = np.minimum(xx % (N // 4), N // 4 - xx % (N // 4)) < 3
ptint = np.array([[0.48, 0.40, 0.31], [0.44, 0.37, 0.29], [0.52, 0.43, 0.33], [0.46, 0.39, 0.32]])[plank % 4]
wood = ptint * (0.78 + 0.22 * g2[..., None]) * (0.85 + 0.25 * n[..., None])
wood = wood * 0.85 + np.array([0.5, 0.5, 0.48]) * 0.15   # silvered weathering
wood[gap] *= 0.25
save(wood, "weathered_cedar.png")
save(normal_from_height(np.where(gap, 0.0, 0.5 + 0.2 * g2), 2.0), "weathered_cedar_nrm.png")

# 4. granite with lichen (ridge cairn)
speck = rng.random((N, N)); gr = 0.46 + 0.16 * n + 0.10 * (speck > 0.93) - 0.12 * (speck < 0.06)
col = np.dstack([gr * 0.98, gr * 0.97, gr * 1.0])
lich = np.clip((fbm(N, 71, 5, 8) - 0.58) * 6, 0, 1)
col = col * (1 - lich[..., None]) + np.array([0.62, 0.66, 0.42]) * lich[..., None]
save(col, "granite_lichen.png"); save(normal_from_height(n * 2 + fine * 0.8, 3.0), "granite_lichen_nrm.png")

# 5. reed / cattail card (RGBA, alpha mask) 256 x 512
W, H = 256, 512
im = Image.new("RGBA", (W, H), (60, 70, 40, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(81)
for k in range(46):
    x0 = r.uniform(12, W - 12); lean = r.uniform(-40, 40); top = r.uniform(30, 200); w = r.uniform(3, 6)
    c = tuple(int(v) for v in (np.array([86, 104, 52]) * r.uniform(0.75, 1.2) + np.array([30, 20, 0]) * r.uniform(0, 1)))
    pts = [(x0 - w / 2, H), (x0 + w / 2, H), (x0 + lean + 0.6, top), (x0 + lean - 0.6, top)]
    d.polygon(pts, fill=c + (255,))
    if k % 6 == 0:   # cattail head
        cx = x0 + lean * 0.85; cy = top + (H - top) * 0.15
        d.rounded_rectangle([cx - 5, cy - 22, cx + 5, cy + 22], 5, fill=(92, 60, 34, 255))
im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save(os.path.join(OUT, "reed_card.png")); print("wrote reed_card.png")

# 6. banner cloth (campus): crimson field, gold border and chevron crest, subtle weave
W, H = 256, 512
weave = (np.sin(np.arange(W) * 1.9)[None, :] * np.sin(np.arange(H) * 1.9)[:, None]) * 0.04
col = np.zeros((H, W, 3)) + np.array([0.56, 0.08, 0.10])
col *= (1 + weave[..., None]) * (0.9 + 0.15 * fbm(512, 91, 3, 4)[:H, :W][..., None])
img = Image.fromarray(np.clip(col * 255, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
gold = (230, 176, 60)
d.rectangle([10, 10, W - 11, H - 11], outline=gold, width=7)
d.polygon([(W / 2, 120), (W - 52, 230), (W - 52, 270), (W / 2, 165), (52, 270), (52, 230)], fill=gold)   # chevron
d.polygon([(W / 2, 200), (W - 52, 310), (W - 52, 350), (W / 2, 245), (52, 350), (52, 310)], fill=gold)
d.ellipse([W / 2 - 26, 50, W / 2 + 26, 102], outline=gold, width=6)
for k in range(6): d.polygon([(28 + k * 40, H - 11), (48 + k * 40, H - 50), (68 + k * 40, H - 11)], fill=(120, 14, 18))
img.save(os.path.join(OUT, "banner_cloth.png")); print("wrote banner_cloth.png")
