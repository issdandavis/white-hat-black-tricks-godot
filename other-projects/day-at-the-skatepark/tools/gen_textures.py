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

# 1. WEATHERED COASTAL CONCRETE (1024x1024)
S = 1024
n_macro = fbm_tileable(S, 4, 4, seed=101)
n_med   = fbm_tileable(S, 4, 16, seed=102)
n_fine  = fbm_tileable(S, 3, 64, seed=103)
puddle_n = fbm_tileable(S, 4, 3, seed=104)

# Slab grid expansion joints (4x4 slabs)
yy, xx = np.mgrid[0:S, 0:S]
step = S // 4
dist_x = np.minimum(xx % step, step - (xx % step))
dist_y = np.minimum(yy % step, step - (yy % step))
joint = np.clip(1.0 - np.minimum(dist_x, dist_y) / 4.5, 0.0, 1.0)
moss_zone = np.clip(1.0 - np.minimum(dist_x, dist_y) / 18.0, 0.0, 1.0) * np.clip((n_med - 0.45) * 3.0, 0.0, 1.0)

# Damp puddles (smooth mask)
puddle = np.clip((puddle_n - 0.54) * 5.5, 0.0, 1.0)
puddle = puddle * (1.0 - joint * 0.7)

# Subtle urethane wheel scuff arcs
scuff_img = Image.new("L", (S, S), 0)
sd = ImageDraw.Draw(scuff_img)
for i in range(45):
    x0 = int(rng.integers(0, S))
    y0 = int(rng.integers(0, S))
    x1 = x0 + int(rng.integers(-90, 90))
    y1 = y0 + int(rng.integers(-90, 90))
    sd.line([(x0, y0), (x1, y1)], fill=int(rng.integers(30, 85)), width=int(rng.integers(2, 5)))
scuff_img = scuff_img.filter(ImageFilter.GaussianBlur(1.5))
scuff = np.asarray(scuff_img, dtype=np.float32) / 255.0

base_tone = 0.62 + (n_macro - 0.5) * 0.14 + (n_med - 0.5) * 0.08 + (n_fine - 0.5) * 0.05
# Warm-cool coastal weathered grey concrete
cr = base_tone * 0.96
cg = base_tone * 0.95
cb = base_tone * 0.91

# Darken expansion joints
cr *= (1.0 - joint * 0.52)
cg *= (1.0 - joint * 0.52)
cb *= (1.0 - joint * 0.50)

# Mossy seam tint
cr = cr * (1.0 - moss_zone * 0.35) + 0.19 * (moss_zone * 0.35)
cg = cg * (1.0 - moss_zone * 0.35) + 0.31 * (moss_zone * 0.35)
cb = cb * (1.0 - moss_zone * 0.35) + 0.16 * (moss_zone * 0.35)

# Darken damp puddles + slight sky tint
cr *= (1.0 - puddle * 0.24)
cg *= (1.0 - puddle * 0.22)
cb *= (1.0 - puddle * 0.18)

# Scuff streaks
cr *= (1.0 - scuff * 0.22)
cg *= (1.0 - scuff * 0.22)
cb *= (1.0 - scuff * 0.22)

conc_alb = np.stack([cr, cg, cb], axis=-1)
Image.fromarray(np.clip(conc_alb * 255, 0, 255).astype(np.uint8)).save(f"{OUT}/concrete_albedo.png")

conc_h = n_med * 0.45 + n_fine * 0.35 - joint * 0.85
height_to_normal(conc_h, strength=3.0).save(f"{OUT}/concrete_normal.png")

# Roughness: dry 0.82, damp puddle 0.14, waxed/scuffed 0.45
conc_rough = 0.82 + (n_med - 0.5) * 0.12 - puddle * 0.66 - scuff * 0.18 + joint * 0.12
Image.fromarray(np.clip(conc_rough * 255, 25, 245).astype(np.uint8), mode="L").save(f"{OUT}/concrete_roughness.png")

# 2. RAIN-DAMP COASTAL ASPHALT (1024x1024)
a_macro = fbm_tileable(S, 4, 4, seed=201)
a_fine  = fbm_tileable(S, 4, 48, seed=202)
a_puddle = np.clip((fbm_tileable(S, 4, 3, seed=203) - 0.52) * 5.0, 0.0, 1.0)
speckle = rng.random((S, S), dtype=np.float32) * 0.08

ab = 0.22 + (a_macro - 0.5) * 0.07 + (a_fine - 0.5) * 0.06 + speckle
ar = ab * 0.96 * (1.0 - a_puddle * 0.32)
ag = ab * 0.98 * (1.0 - a_puddle * 0.30)
abl = ab * 1.03 * (1.0 - a_puddle * 0.24)
Image.fromarray(np.clip(np.stack([ar, ag, abl], axis=-1) * 255, 0, 255).astype(np.uint8)).save(f"{OUT}/asphalt_albedo.png")
height_to_normal(a_fine * 0.6 + speckle * 0.4 * (1.0 - a_puddle * 0.85), strength=3.5).save(f"{OUT}/asphalt_normal.png")
a_rough = 0.86 + (a_macro - 0.5) * 0.10 - a_puddle * 0.72
Image.fromarray(np.clip(a_rough * 255, 20, 245).astype(np.uint8), mode="L").save(f"{OUT}/asphalt_roughness.png")

# 3. WEATHERED PNW CEDAR TIMBER (1024x1024)
w_n = fbm_tileable(S, 4, 6, seed=301)
w_fine = fbm_tileable(S, 3, 32, seed=302)
yy_f = yy.astype(np.float32) / S
xx_f = xx.astype(np.float32) / S
rings = np.sin((xx_f * 28.0 + w_n * 3.5) * math.pi * 2.0) * 0.5 + 0.5
plank_seam = np.clip(1.0 - np.minimum(xx % 128, 128 - (xx % 128)) / 3.0, 0.0, 1.0)
wr = (0.44 + rings * 0.12 + (w_fine - 0.5) * 0.08) * (1.0 - plank_seam * 0.55)
wg = (0.28 + rings * 0.08 + (w_fine - 0.5) * 0.06) * (1.0 - plank_seam * 0.55)
wb = (0.18 + rings * 0.05 + (w_fine - 0.5) * 0.05) * (1.0 - plank_seam * 0.55)
Image.fromarray(np.clip(np.stack([wr, wg, wb], axis=-1) * 255, 0, 255).astype(np.uint8)).save(f"{OUT}/cedar_albedo.png")
height_to_normal(rings * 0.35 + w_fine * 0.25 - plank_seam * 0.9, strength=2.8).save(f"{OUT}/cedar_normal.png")
w_rough = 0.78 - rings * 0.12 + plank_seam * 0.15
Image.fromarray(np.clip(w_rough * 255, 50, 240).astype(np.uint8), mode="L").save(f"{OUT}/cedar_roughness.png")

# 4. GALVANIZED / SCUFFED GRIND STEEL (512x512)
SM = 512
st_n = fbm_tileable(SM, 4, 8, seed=401)
st_f = fbm_tileable(SM, 3, 48, seed=402)
# Longitudinal grind streaks along X
streak = np.repeat(rng.random((SM, 1), dtype=np.float32), SM, axis=1)
streak = np.asarray(Image.fromarray((streak * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0
sv = 0.68 + (st_n - 0.5) * 0.12 + (streak - 0.5) * 0.14
Image.fromarray(np.clip(np.stack([sv*0.97, sv*0.99, sv*1.02], axis=-1) * 255, 0, 255).astype(np.uint8)).save(f"{OUT}/steel_albedo.png")
height_to_normal(st_f * 0.3 + streak * 0.25, strength=1.5).save(f"{OUT}/steel_normal.png")
st_r = 0.34 + (st_n - 0.5) * 0.18 - streak * 0.14
Image.fromarray(np.clip(st_r * 255, 30, 180).astype(np.uint8), mode="L").save(f"{OUT}/steel_roughness.png")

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

# 5. HARBOR END SKATEPARK WELCOME SIGN (1024x512)
sign = Image.new("RGB", (1024, 512), (24, 52, 58))
sd = ImageDraw.Draw(sign)
# Woodgrain subtle horizontal lines
for y in range(0, 512, 3):
    v = int(rng.integers(-6, 7))
    sd.line([(0, y), (1024, y)], fill=(max(0, 24+v), max(0, 52+v), max(0, 58+v)), width=2)
# Cream border frame
sd.rounded_rectangle([24, 24, 1000, 488], radius=18, outline=(238, 222, 186), width=10)
sd.rounded_rectangle([42, 42, 982, 470], radius=12, outline=(209, 149, 76), width=4)
# Little PNW pine trees on left & right
for px in [115, 909]:
    sd.polygon([(px, 115), (px-42, 200), (px+42, 200)], fill=(54, 108, 76))
    sd.polygon([(px, 155), (px-52, 250), (px+52, 250)], fill=(44, 92, 66))
    sd.rectangle([px-10, 250, px+10, 285], fill=(116, 74, 46))

f_title = load_font(68, bold=True)
f_sub   = load_font(34, bold=True)
f_motto = load_font(26, bold=False)

sd.text((512, 128), "HARBOR END", fill=(246, 233, 200), font=f_title, anchor="mm")
sd.text((512, 208), "SKATEPARK", fill=(238, 174, 88), font=f_title, anchor="mm")
sd.line([(200, 268), (824, 268)], fill=(209, 149, 76), width=4)
sd.text((512, 316), "EST. 1998  ·  WATERFRONT LOT  ·  OPEN DAWN TO DUSK", fill=(224, 232, 228), font=f_sub, anchor="mm")
sd.text((512, 382), "\"Put in enough pushes, you get enough speed.\"", fill=(240, 212, 158), font=f_motto, anchor="mm")
sd.text((512, 426), "PORT HARBOR PARKS & REC  ·  HELMETS ENCOURAGED  ·  NO GLASS", fill=(165, 195, 192), font=load_font(20, bold=True), anchor="mm")
sign.save(f"{OUT}/harbor_sign_face.png")

# 6. COMMUNITY FLYER / BULLETIN BOARD (1024x768)
cork_n = fbm_tileable(768, 4, 24, seed=501)
cork = np.zeros((768, 1024, 3), dtype=np.uint8)
cork_full = np.asarray(Image.fromarray((cork_n * 255).astype(np.uint8)).resize((1024, 768)), dtype=np.float32) / 255.0
cork[..., 0] = np.clip((0.60 + (cork_full - 0.5) * 0.22) * 255, 0, 255)
cork[..., 1] = np.clip((0.43 + (cork_full - 0.5) * 0.18) * 255, 0, 255)
cork[..., 2] = np.clip((0.27 + (cork_full - 0.5) * 0.14) * 255, 0, 255)
board = Image.fromarray(cork, mode="RGB")

def paste_flyer(base, xy, size, angle, bg, accent, title, lines, pin_col=(215, 48, 42)):
    w, h = size
    fl = Image.new("RGBA", (w, h), bg + (255,))
    d = ImageDraw.Draw(fl)
    d.rectangle([0, 0, w-1, h-1], outline=(40, 38, 36, 255), width=4)
    d.rectangle([10, 10, w-11, 74], fill=accent + (255,))
    d.text((w//2, 42), title, fill=(255, 250, 240, 255), font=load_font(26, bold=True), anchor="mm")
    y = 98
    for i, ln in enumerate(lines):
        col = (28, 30, 34, 255) if i % 2 == 0 else (72, 48, 36, 255)
        d.text((w//2, y), ln, fill=col, font=load_font(20, bold=(i==0)), anchor="mm")
        y += 34
    # Pushpin at top center
    d.ellipse([w//2-11, 14, w//2+11, 36], fill=pin_col + (255,), outline=(30, 20, 20, 255), width=2)
    rot = fl.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    base.paste(rot, xy, rot)

paste_flyer(board, (38, 36), (305, 315), -3.5, (250, 238, 205), (196, 68, 42),
            "HARBOR SKATE JAM",
            ["SATURDAY · 4:00 PM", "Bowl + Cedar Log Wall", "Best Carve & Best Bail", "Free Hot Cider & Stickers", "All Wheels Welcome!"],
            pin_col=(220, 52, 44))

paste_flyer(board, (365, 28), (300, 300), 2.8, (226, 240, 245), (36, 86, 118),
            "KHEC 88.9 FM",
            ["HARBOR STATE RADIO", "Late-Night Coastal Synth", "& Garage Rock", "Call the Booth: 555-0188", "Student Run Since '94"],
            pin_col=(48, 128, 210))

paste_flyer(board, (685, 42), (300, 310), -2.0, (248, 244, 232), (56, 114, 72),
            "LOST: MAPLE DECK",
            ["Harbor Pine Sunset Art", "Left by Seawall Bench", "Indy Trucks · Cream Wheels", "Reward: 2 Giant Muffins", "from Cafe Row!"],
            pin_col=(230, 175, 40))

paste_flyer(board, (52, 390), (310, 310), 2.2, (252, 232, 218), (154, 62, 92),
            "THE SALTY FERNS",
            ["LIVE AT THE BOATHOUSE", "FRIDAY 7 PM · ALL AGES", "w/ Concrete Echoes", "Bring a Rain Jacket", "$5 at the Door"],
            pin_col=(180, 50, 130))

paste_flyer(board, (382, 375), (295, 325), -2.4, (242, 246, 224), (92, 110, 52),
            "PARK ETIQUETTE",
            ["1. Take turns in the bowl", "2. Wax ledges, not stairs", "3. Pack out your cans", "4. Respect the seagulls", "   (they were here first)"],
            pin_col=(52, 150, 74))

paste_flyer(board, (694, 392), (295, 315), 3.2, (238, 232, 248), (88, 64, 132),
            "SUNDAY DROP-IN",
            ["BEGINNER SKATE CLINIC", "9:30 AM · FLAT LOT", "Spare Pads & Helmets", "Woods, Water, Wheels.", "Hosted by Harbor Rec"],
            pin_col=(220, 96, 48))

board.save(f"{OUT}/flyer_board_face.png")
print("Generated all PBR textures & signage art in", OUT)
