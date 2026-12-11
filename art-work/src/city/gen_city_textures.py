"""Procedural city textures for the fidelity push (Graphy 2). Python + numpy + Pillow.
Wet asphalt is made FROM the CC0 Poly Haven asphalt_02 set. Decals and glass are made from scratch.
Output: art-work/city/textures_2k/<set>/... and art-work/city/decals/..."""
import numpy as np, os
from PIL import Image, ImageFilter
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../city"))
N = 2048
rng = np.random.default_rng(7)

def fbm(n, octaves=6, base=4, seed=0, tile=True):
    r = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = base * 2 ** o
        g = r.random((s, s)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC) if not tile else \
            Image.fromarray((np.tile(g, (3, 3)) * 255).astype(np.uint8)).resize((n * 3, n * 3), Image.BICUBIC).crop((n, n, 2 * n, 2 * n))
        out += np.asarray(img, np.float32) / 255 * amp; tot += amp; amp *= 0.5
    return out / tot

def save(a, path, mode=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    a = np.clip(a, 0, 1)
    Image.fromarray((a * 255).astype(np.uint8), mode).save(path); print("WROTE", os.path.relpath(path, R))

def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- wet asphalt from asphalt_02 ----------
src = os.path.join(R, "textures_2k/asphalt_02/asphalt_02_")
diff = np.asarray(Image.open(src + "diff_2k.jpg"), np.float32) / 255
rough = np.asarray(Image.open(src + "rough_2k.jpg").convert("L"), np.float32) / 255
nor = np.asarray(Image.open(src + "nor_gl_2k.jpg"), np.float32) / 255
puddle_n = fbm(N, 6, 3, seed=11)
puddle = smooth(puddle_n, 0.56, 0.60)          # standing water (tileable)
damp = smooth(puddle_n, 0.38, 0.56)            # darker wet ring around puddles
wetness = np.maximum(puddle, 0.55 + 0.45 * damp)  # whole road is rain-wet, puddles fully wet
d_w = diff * (1 - 0.45 * wetness[..., None])   # wet surfaces darken (porous)
d_w = d_w * (1 - 0.15 * puddle[..., None])
r_w = rough * (1 - 0.65 * wetness) * (1 - puddle) + 0.03 * puddle
flat = np.array([0.5, 0.5, 1.0], np.float32)
n_w = nor * (1 - puddle[..., None]) + flat * puddle[..., None]  # water surface is flat
o = os.path.join(R, "textures_2k/asphalt_02_wet/asphalt_02_wet_")
save(d_w, o + "diff_2k.png"); save(r_w, o + "rough_2k.png"); save(n_w, o + "nor_gl_2k.png")
save(puddle, o + "puddle_mask_2k.png")
Image.open(src + "ao_2k.jpg").save(o + "ao_2k.png")

# ---------- storefront glass (smudges, not logos) ----------
sm = fbm(1024, 6, 6, seed=3); streak = fbm(1024, 4, 2, seed=5)
streak = np.asarray(Image.fromarray((streak * 255).astype(np.uint8)).resize((64, 1024)).resize((1024, 1024), Image.BICUBIC), np.float32) / 255
g_r = 0.03 + 0.10 * smooth(sm, 0.55, 0.8) + 0.06 * smooth(streak, 0.55, 0.75)
o = os.path.join(R, "textures_2k/storefront_glass/storefront_glass_")
save(g_r, o + "rough_1k.png")
save(np.dstack([np.full_like(sm, 0.62), np.full_like(sm, 0.70), np.full_like(sm, 0.72)]) * (1 - 0.1 * sm[..., None]), o + "tint_1k.png")

# ---------- decals (RGBA, albedo in RGB, coverage in A; plus a roughness map per decal) ----------
D = os.path.join(R, "decals")
def decal(name, rgb, alpha, rgh):
    save(np.dstack([rgb, alpha]), os.path.join(D, name + "_albedo.png"), "RGBA")
    save(rgh, os.path.join(D, name + "_rough.png"))
S = 1024; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
# puddle: irregular blob, mirror-flat
bn = fbm(S, 5, 4, seed=21, tile=False)
rad = np.hypot(xx - 0.5, (yy - 0.5) * 1.6)
a = smooth(0.42 - rad + 0.18 * (bn - 0.5), 0.0, 0.04)
decal("puddle", np.dstack([np.full_like(a, 0.05)] * 3), a * 0.85, 0.02 + 0.0 * a)
# cracks: random-walk lines
img = Image.new("L", (S, S), 0); from PIL import ImageDraw; dr = ImageDraw.Draw(img)
r2 = np.random.default_rng(4)
for k in range(5):
    x, y = S * 0.5, S * 0.5; ang = r2.random() * 6.28; w = 5
    for i in range(70):
        ang += r2.normal(0, 0.35); nx, ny = x + np.cos(ang) * 8, y + np.sin(ang) * 8
        dr.line([(x, y), (nx, ny)], fill=255, width=max(1, int(w))); x, y = nx, ny; w *= 0.975
        if r2.random() < 0.04:
            bx, by, ba = x, y, ang + r2.choice([-1, 1]) * 0.9
            for j in range(18):
                ba += r2.normal(0, 0.4); nbx, nby = bx + np.cos(ba) * 7, by + np.sin(ba) * 7
                dr.line([(bx, by), (nbx, nby)], fill=200, width=2); bx, by = nbx, nby
c = np.asarray(img.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
decal("crack", np.dstack([np.full_like(c, 0.04)] * 3), smooth(c, 0.1, 0.6), 0.9 - 0.0 * c)
# grime: soft dirt stain for wall bases and corners (no graffiti, no text)
gn = fbm(S, 6, 3, seed=31, tile=False)
fall = smooth(yy, 0.35, 1.0) ** 1.6                # heavier at the bottom edge
drip = np.asarray(Image.fromarray((fbm(S, 3, 8, seed=32, tile=False) * 255).astype(np.uint8)).resize((96, S)).resize((S, S), Image.BICUBIC), np.float32) / 255
ga = np.clip(fall * smooth(gn, 0.3, 0.7) + 0.35 * smooth(drip, 0.55, 0.7) * yy, 0, 1) * 0.8
decal("grime", np.dstack([0.18 + 0.05 * gn, 0.16 + 0.04 * gn, 0.12 + 0.03 * gn]), ga, 0.75 + 0.1 * gn)
# road paint: worn white stripe and double yellow, 1024x256 strips
for nm, col, bands in (("roadpaint_white", (0.86, 0.86, 0.82), [(0.30, 0.70)]),
                       ("roadpaint_yellow_double", (0.90, 0.70, 0.18), [(0.15, 0.40), (0.60, 0.85)])):
    H = 256; y2 = np.mgrid[0:H, 0:S][0].astype(np.float32) / H
    m = np.zeros((H, S), np.float32)
    for a0, a1 in bands:
        m = np.maximum(m, smooth(y2, a0, a0 + 0.02) * (1 - smooth(y2, a1 - 0.02, a1)))
    wear = np.asarray(Image.fromarray((fbm(S, 6, 4, seed=41) * 255).astype(np.uint8)).resize((S, H)), np.float32) / 255
    pits = np.random.default_rng(42).random((H, S)) < 0.06
    alpha = m * smooth(wear, 0.28, 0.45) * (1 - 0.8 * pits)
    rgb = np.dstack([np.full_like(m, col[0]), np.full_like(m, col[1]), np.full_like(m, col[2])]) * (0.85 + 0.15 * wear[..., None])
    decal(nm, rgb, alpha, np.full_like(m, 0.55))
