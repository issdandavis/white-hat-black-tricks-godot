#!/usr/bin/env python3
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = "/workspace/day-at-the-skatepark/assets/textures"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(42)

def fbm_tileable(size, octaves=5, base_freq=4, seed=42):
    r = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 0.5
    norm = 0.0
    for o in range(octaves):
        freq = base_freq * (2 ** o)
        grid = r.random((freq, freq), dtype=np.float32)
        img = Image.fromarray((grid * 255).astype(np.uint8), mode="L").resize((size, size), Image.Resampling.BICUBIC)
        acc += (np.asarray(img, dtype=np.float32) / 255.0) * amp
        norm += amp
        amp *= 0.5
    return acc / norm

def height_to_normal(h, strength=2.5):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    dz = np.ones_like(h)
    length = np.sqrt(dx*dx + dy*dy + dz*dz)
    nx = (-dx / length) * 0.5 + 0.5
    ny = (-dy / length) * 0.5 + 0.5
    nz = (dz / length) * 0.5 + 0.5
    rgb = np.stack([nx, ny, nz], axis=-1)
    return Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), mode="RGB")

# 1. WEATHERED COASTAL CONCRETE (1024x1024) - subtle hairline joints, 2x2 large slabs, rich damp puddles
S = 1024
n_macro = fbm_tileable(S, 4, 4, seed=101)
n_med   = fbm_tileable(S, 4, 16, seed=102)
n_fine  = fbm_tileable(S, 3, 64, seed=103)
puddle_n = fbm_tileable(S, 4, 3, seed=104)

yy, xx = np.mgrid[0:S, 0:S]
step = S // 2  # 2x2 large architectural concrete pours
dist_x = np.minimum(xx % step, step - (xx % step))
dist_y = np.minimum(yy % step, step - (yy % step))
joint = np.clip(1.0 - np.minimum(dist_x, dist_y) / 2.6, 0.0, 1.0)
moss_zone = np.clip(1.0 - np.minimum(dist_x, dist_y) / 14.0, 0.0, 1.0) * np.clip((n_med - 0.52) * 3.0, 0.0, 1.0)

puddle = np.clip((puddle_n - 0.55) * 5.2, 0.0, 1.0) * (1.0 - joint * 0.5)

scuff_img = Image.new("L", (S, S), 0)
sd = ImageDraw.Draw(scuff_img)
for i in range(55):
    x0 = int(rng.integers(0, S))
    y0 = int(rng.integers(0, S))
    x1 = x0 + int(rng.integers(-110, 110))
    y1 = y0 + int(rng.integers(-110, 110))
    sd.line([(x0, y0), (x1, y1)], fill=int(rng.integers(25, 70)), width=int(rng.integers(2, 4)))
scuff_img = scuff_img.filter(ImageFilter.GaussianBlur(1.5))
scuff = np.asarray(scuff_img, dtype=np.float32) / 255.0

base_tone = 0.60 + (n_macro - 0.5) * 0.16 + (n_med - 0.5) * 0.08 + (n_fine - 0.5) * 0.04
cr = base_tone * 0.96
cg = base_tone * 0.95
cb = base_tone * 0.91

# Subtle realistic saw-cut joints (0.20 instead of 0.52!)
cr *= (1.0 - joint * 0.22)
cg *= (1.0 - joint * 0.22)
cb *= (1.0 - joint * 0.21)

# Subtle mossy seam tint
cr = cr * (1.0 - moss_zone * 0.26) + 0.17 * (moss_zone * 0.26)
cg = cg * (1.0 - moss_zone * 0.26) + 0.28 * (moss_zone * 0.26)
cb = cb * (1.0 - moss_zone * 0.26) + 0.14 * (moss_zone * 0.26)

# Damp puddles
cr *= (1.0 - puddle * 0.22)
cg *= (1.0 - puddle * 0.20)
cb *= (1.0 - puddle * 0.16)

# Urethane scuffs
cr *= (1.0 - scuff * 0.18)
cg *= (1.0 - scuff * 0.18)
cb *= (1.0 - scuff * 0.18)

Image.fromarray(np.clip(np.stack([cr, cg, cb], axis=-1) * 255, 0, 255).astype(np.uint8)).save(f"{OUT}/concrete_albedo.png")
height_to_normal(n_med * 0.40 + n_fine * 0.30 - joint * 0.55, strength=2.4).save(f"{OUT}/concrete_normal.png")
conc_rough = 0.84 + (n_med - 0.5) * 0.10 - puddle * 0.70 - scuff * 0.16 + joint * 0.08
Image.fromarray(np.clip(conc_rough * 255, 22, 245).astype(np.uint8), mode="L").save(f"{OUT}/concrete_roughness.png")

# Font helper
def load_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

# 5. HARBOR END SKATEPARK WELCOME SIGN (1024x512) - generous margins so zero clipping!
sign = Image.new("RGB", (1024, 512), (22, 50, 56))
sd = ImageDraw.Draw(sign)
for y in range(0, 512, 3):
    v = int(rng.integers(-5, 6))
    sd.line([(0, y), (1024, y)], fill=(max(0, 22+v), max(0, 50+v), max(0, 56+v)), width=2)
sd.rounded_rectangle([28, 26, 996, 486], radius=18, outline=(238, 222, 186), width=9)
sd.rounded_rectangle([46, 44, 978, 468], radius=12, outline=(209, 149, 76), width=4)
for px in [120, 904]:
    sd.polygon([(px, 110), (px-38, 192), (px+38, 192)], fill=(54, 108, 76))
    sd.polygon([(px, 148), (px-48, 240), (px+48, 240)], fill=(42, 88, 62))
    sd.rectangle([px-9, 240, px+9, 274], fill=(116, 74, 46))

sd.text((512, 124), "HARBOR END", fill=(246, 233, 200), font=load_font(66, bold=True), anchor="mm")
sd.text((512, 204), "SKATEPARK", fill=(238, 174, 88), font=load_font(66, bold=True), anchor="mm")
sd.line([(180, 266), (844, 266)], fill=(209, 149, 76), width=4)
sd.text((512, 314), "EST. 1998 · WATERFRONT LOT · OPEN DAWN TO DUSK", fill=(228, 236, 232), font=load_font(26, bold=True), anchor="mm")
sd.text((512, 376), "\"Put in enough pushes, you get enough speed.\"", fill=(242, 214, 160), font=load_font(25, bold=False), anchor="mm")
sd.text((512, 424), "PORT HARBOR PARKS & REC  ·  HELMETS ENCOURAGED  ·  NO GLASS", fill=(168, 198, 195), font=load_font(19, bold=True), anchor="mm")
sign.save(f"{OUT}/harbor_sign_face.png")
print("Updated concrete PBR & Harbor End welcome sign texture!")
