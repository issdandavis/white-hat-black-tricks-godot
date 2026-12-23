#!/usr/bin/env python3
"""
Generate high-craft Fable-II / PNW Harbor End PBR texture maps for the
Day at the Skatepark visual upgrade pass.
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEX = "/workspace/day-at-the-skatepark/assets/textures"
os.makedirs(TEX, exist_ok=True)
rng = np.random.default_rng(42)

def tileable_noise(size, octaves=(4, 8, 16, 32), weights=(0.45, 0.30, 0.15, 0.10), seed=1):
    r = np.random.default_rng(seed)
    out = np.zeros((size, size), dtype=np.float32)
    y = np.linspace(0, 1, size, endpoint=False)
    x = np.linspace(0, 1, size, endpoint=False)
    xx, yy = np.meshgrid(x, y)
    for freq, w in zip(octaves, weights):
        grid = r.random((freq, freq)).astype(np.float32)
        gx = xx * freq
        gy = yy * freq
        ix = np.floor(gx).astype(np.int32) % freq
        iy = np.floor(gy).astype(np.int32) % freq
        fx = gx - np.floor(gx)
        fy = gy - np.floor(gy)
        sx = fx * fx * (3.0 - 2.0 * fx)
        sy = fy * fy * (3.0 - 2.0 * fy)
        c00 = grid[iy, ix]
        c10 = grid[iy, (ix + 1) % freq]
        c01 = grid[(iy + 1) % freq, ix]
        c11 = grid[(iy + 1) % freq, (ix + 1) % freq]
        n = (c00 * (1 - sx) + c10 * sx) * (1 - sy) + (c01 * (1 - sx) + c11 * sx) * sy
        out += n * w
    out = (out - out.min()) / max(1e-5, out.max() - out.min())
    return out

def height_to_normal(h, strength=2.2):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    dz = np.ones_like(h)
    inv = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz)
    nx = (-dx * inv * 0.5 + 0.5) * 255.0
    ny = (-dy * inv * 0.5 + 0.5) * 255.0
    nz = (dz * inv * 0.5 + 0.5) * 255.0
    return np.stack([nx, ny, nz], axis=-1).clip(0, 255).astype(np.uint8)

def save_rgb(arr, name):
    Image.fromarray(arr.clip(0, 255).astype(np.uint8), mode="RGB").save(os.path.join(TEX, name))

def save_gray(arr, name):
    Image.fromarray(arr.clip(0, 255).astype(np.uint8), mode="L").save(os.path.join(TEX, name))

# 1. WEATHERED BALTIC BIRCH SKATE RAMP PLYWOOD (with seams, bolts, wheel scuffs, PG stickers)
def make_plywood_ramp():
    S = 1024
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    n1 = tileable_noise(S, (4, 10, 24, 48), (0.45, 0.30, 0.15, 0.10), seed=101)
    grain = np.sin((x * 38.0 + n1 * 4.5) * math.pi * 2.0) * 0.5 + 0.5
    fine = tileable_noise(S, (16, 48, 96), (0.5, 0.3, 0.2), seed=102)

    # Warm honey Baltic birch base
    r = 186 + (grain - 0.5) * 28 + (n1 - 0.5) * 24 + (fine - 0.5) * 14
    g = 148 + (grain - 0.5) * 24 + (n1 - 0.5) * 20 + (fine - 0.5) * 12
    b = 102 + (grain - 0.5) * 18 + (n1 - 0.5) * 16 + (fine - 0.5) * 10
    h = 0.55 + grain * 0.14 + fine * 0.08
    rough = 0.62 + (1.0 - grain) * 0.12 + fine * 0.08

    # Subtle panel color shift across 2x2 plywood sheets
    px_i = (x * 2.0).astype(np.int32)
    py_i = (y * 2.0).astype(np.int32)
    panel_shift = ((px_i * 7 + py_i * 13) % 4 - 1.5) * 6.0
    r += panel_shift; g += panel_shift * 0.9; b += panel_shift * 0.7

    # Panel seam grooves at 0.0 and 0.5
    for pos in (0.0, 0.5):
        dm_x = np.minimum(np.abs(x - pos), 1.0 - np.abs(x - pos))
        dm_y = np.minimum(np.abs(y - pos), 1.0 - np.abs(y - pos))
        seam = np.maximum(np.exp(-(dm_x / 0.0022) ** 2), np.exp(-(dm_y / 0.0022) ** 2))
        r *= (1.0 - 0.52 * seam)
        g *= (1.0 - 0.52 * seam)
        b *= (1.0 - 0.52 * seam)
        h -= seam * 0.35
        rough += seam * 0.25

    img = Image.fromarray(np.stack([r, g, b], axis=-1).clip(0, 255).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")

    # Countersunk screw heads along panel edges
    for sx_p in (0.025, 0.475, 0.525, 0.975):
        for sy_p in np.linspace(0.06, 0.94, 8):
            cx, cy = int(sx_p * S), int(sy_p * S)
            draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(72, 68, 64, 210), outline=(42, 38, 34, 220))
            draw.line((cx - 2, cy, cx + 2, cy), fill=(35, 32, 30, 230), width=1)

    # Dark urethane wheel skid & grind scuff streaks
    pr = random.Random(77)
    for _ in range(44):
        x0 = pr.randint(40, S - 40)
        y0 = pr.randint(40, S - 40)
        length = pr.randint(60, 220)
        ang = pr.uniform(-0.35, 0.35) + math.pi * 0.5
        x1 = int(x0 + math.cos(ang) * length)
        y1 = int(y0 + math.sin(ang) * length)
        alpha = pr.randint(24, 62)
        w = pr.randint(3, 8)
        draw.line((x0, y0, x1, y1), fill=(34, 30, 28, alpha), width=w)

    # Subtle PG Harbor End skate stickers (weathered)
    # Sticker 1: Teal oval "HARBOR END"
    draw.rounded_rectangle((118, 185, 258, 240), radius=16, fill=(28, 108, 114, 210), outline=(235, 225, 198, 220), width=3)
    draw.text((134, 204), "HARBOR END", fill=(242, 232, 205, 225))
    # Sticker 2: Warm amber diamond "PNW SKATE"
    draw.polygon([(740, 620), (805, 668), (740, 716), (675, 668)], fill=(198, 112, 42, 205), outline=(245, 236, 215, 210))
    draw.text((706, 661), "CEDAR CO.", fill=(248, 240, 222, 225))
    # Sticker 3: Pine green badge
    draw.ellipse((280, 740, 354, 814), fill=(36, 78, 56, 205), outline=(238, 224, 188, 210), width=3)
    draw.polygon([(317, 756), (336, 796), (298, 796)], fill=(238, 224, 188, 210))

    img.save(os.path.join(TEX, "plywood_ramp_albedo.png"))
    save_rgb(height_to_normal(h, 2.4), "plywood_ramp_normal.png")
    save_gray((rough * 255.0).clip(45, 245), "plywood_ramp_roughness.png")
    print("Generated plywood_ramp PBR set")

# 2. WEATHERED SKATEPARK CONCRETE WITH WHEEL SCUFFS & WAXED COPING SHEEN
def make_scuffed_concrete():
    S = 1024
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    n1 = tileable_noise(S, (4, 8, 20, 48), (0.42, 0.28, 0.18, 0.12), seed=201)
    n2 = tileable_noise(S, (12, 32, 64), (0.45, 0.35, 0.20), seed=202)

    base = 166 + (n1 - 0.5) * 34 + (n2 - 0.5) * 18
    r = base * 1.01
    g = base * 1.00
    b = base * 0.96
    h = 0.5 + n1 * 0.22 + n2 * 0.14
    rough = 0.72 + (n1 - 0.5) * 0.24 - np.maximum(0.0, 0.42 - n2) * 0.35

    # Control expansion joints (2x2 slab grid)
    for pos in (0.0, 0.5):
        dm_x = np.minimum(np.abs(x - pos), 1.0 - np.abs(x - pos))
        dm_y = np.minimum(np.abs(y - pos), 1.0 - np.abs(y - pos))
        joint = np.maximum(np.exp(-(dm_x / 0.0026) ** 2), np.exp(-(dm_y / 0.0026) ** 2))
        r *= (1.0 - 0.45 * joint); g *= (1.0 - 0.45 * joint); b *= (1.0 - 0.45 * joint)
        h -= joint * 0.40
        rough += joint * 0.20

    # Subtle coastal damp sheen patches
    damp = np.clip((n1 - 0.58) * 2.6, 0.0, 1.0)
    r *= (1.0 - 0.11 * damp); g *= (1.0 - 0.10 * damp); b *= (1.0 - 0.07 * damp)
    rough = rough * (1.0 - 0.52 * damp) + 0.24 * damp

    img = Image.fromarray(np.stack([r, g, b], axis=-1).clip(0, 255).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img, "RGBA")
    pr = random.Random(203)
    for _ in range(55):
        x0 = pr.randint(0, S); y0 = pr.randint(0, S)
        ang = pr.uniform(0, math.pi * 2)
        ln = pr.randint(40, 160)
        draw.line((x0, y0, int(x0 + math.cos(ang)*ln), int(y0 + math.sin(ang)*ln)),
                  fill=(46, 44, 42, pr.randint(16, 42)), width=pr.randint(2, 6))

    img.save(os.path.join(TEX, "concrete_scuffed_albedo.png"))
    save_rgb(height_to_normal(h, 2.6), "concrete_scuffed_normal.png")
    save_gray((rough * 255.0).clip(42, 245), "concrete_scuffed_roughness.png")
    print("Generated concrete_scuffed PBR set")

# 3. WEATHERED PNW CEDAR SHAKE ROOF SHINGLES
def make_shack_shingles():
    S = 512
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    n = tileable_noise(S, (8, 24, 48), (0.5, 0.3, 0.2), seed=301)
    rows = 12
    cols = 10
    ry = (y * rows) % 1.0
    row_id = np.floor(y * rows).astype(np.int32)
    rx = ((x * cols) + (row_id % 2) * 0.5) % 1.0
    col_id = np.floor(x * cols + (row_id % 2) * 0.5).astype(np.int32)
    tile_var = (((row_id * 17 + col_id * 31) % 9) - 4.0) * 5.5

    grain = np.sin((x * 65.0 + n * 3.0) * math.pi * 2.0) * 0.5 + 0.5
    gap_y = np.exp(-((ry) / 0.06) ** 2)
    gap_x = np.maximum(np.exp(-(rx / 0.035) ** 2), np.exp(-((1.0 - rx) / 0.035) ** 2))
    gap = np.maximum(gap_y, gap_x * 0.75)

    moss = np.clip((n - 0.62) * 2.2 * (1.0 - ry), 0.0, 0.65)
    r = (118 + tile_var + (grain - 0.5) * 18) * (1.0 - 0.55 * gap) * (1.0 - 0.35 * moss) + 46 * moss
    g = (84 + tile_var * 0.8 + (grain - 0.5) * 14) * (1.0 - 0.55 * gap) * (1.0 - 0.15 * moss) + 68 * moss
    b = (60 + tile_var * 0.6 + (grain - 0.5) * 10) * (1.0 - 0.55 * gap) * (1.0 - 0.35 * moss) + 34 * moss
    h = (0.35 + ry * 0.55 + grain * 0.08) * (1.0 - 0.75 * gap)
    rough = 0.78 + gap * 0.18 - grain * 0.08

    save_rgb(np.stack([r, g, b], axis=-1), "shack_shingles_albedo.png")
    save_rgb(height_to_normal(h, 3.2), "shack_shingles_normal.png")
    save_gray((rough * 255.0).clip(80, 250), "shack_shingles_roughness.png")
    print("Generated shack_shingles PBR set")

# 4. CHALKBOARD MENU FOR HARBOR END SKATE SHACK & COFFEE WINDOW
def make_chalkboard():
    W, H = 512, 384
    img = Image.new("RGB", (W, H), (28, 34, 32))
    draw = ImageDraw.Draw(img)
    # Subtle chalk dust background
    arr = np.array(img, dtype=np.float32)
    n = tileable_noise(512, (4, 16, 32), (0.5, 0.3, 0.2), seed=401)[:H, :W]
    arr += (n[:, :, None] - 0.5) * 16.0
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img)

    # Cedar border frame inside texture
    draw.rectangle((6, 6, W - 7, H - 7), outline=(145, 96, 54), width=10)
    draw.rectangle((20, 20, W - 21, H - 21), outline=(222, 214, 190), width=2)

    try:
        f_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
        f_med = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
        f_sm  = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except Exception:
        f_big = f_med = f_sm = ImageFont.load_default()

    draw.text((44, 34), "HARBOR END SKATE", fill=(248, 224, 162), font=f_big)
    draw.text((104, 68), "& ESPRESSO WINDOW", fill=(166, 218, 210), font=f_med)
    draw.line((44, 98, W - 44, 98), fill=(215, 205, 180), width=2)

    items = [
        ("Strait Drip Coffee", "$3.00"),
        ("Cedar Bark Mocha", "$4.50"),
        ("Hot Apple Cider", "$3.50"),
        ("Board Wax Puck", "$2.00"),
        ("Loaner Deck / Helmet", "FREE"),
    ]
    yy = 118
    for name, price in items:
        draw.text((46, yy), name, fill=(238, 236, 226), font=f_sm)
        draw.text((W - 108, yy), price, fill=(246, 204, 128), font=f_med)
        yy += 40

    draw.line((44, 324, W - 44, 324), fill=(166, 218, 210), width=2)
    draw.text((78, 336), "OPEN DAWN TO DUSK  *  SKATE SAFE", fill=(232, 226, 205), font=f_sm)
    img.save(os.path.join(TEX, "chalkboard_menu_albedo.png"))
    print("Generated chalkboard_menu_albedo.png")

# 5. DEEP FURROWED CONIFER / ALDER BARK PBR
def make_bark():
    S = 512
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    n1 = tileable_noise(S, (6, 16, 32), (0.5, 0.3, 0.2), seed=501)
    furrow = np.sin((x * 26.0 + n1 * 2.2) * math.pi * 2.0) * 0.5 + 0.5
    plate = np.power(furrow, 0.75)
    r = 68 + plate * 46 + (n1 - 0.5) * 18
    g = 50 + plate * 32 + (n1 - 0.5) * 14
    b = 38 + plate * 22 + (n1 - 0.5) * 10
    h = plate * 0.75 + n1 * 0.25
    save_rgb(np.stack([r, g, b], axis=-1), "foliage_bark_albedo.png")
    save_rgb(height_to_normal(h, 3.8), "foliage_bark_normal.png")
    print("Generated foliage_bark PBR set")

# 6. CRIMSON & CHARCOAL PNW FLANNEL PLAID FOR NPC SKATER
def make_flannel():
    S = 512
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    gx = (x * 6.0) % 1.0
    gy = (y * 6.0) % 1.0
    sx = ((gx < 0.38) | ((gx > 0.48) & (gx < 0.56))).astype(np.float32)
    sy = ((gy < 0.38) | ((gy > 0.48) & (gy < 0.56))).astype(np.float32)
    n = tileable_noise(S, (16, 48), (0.6, 0.4), seed=601)
    r = 162 * (1.0 - 0.48 * sx) * (1.0 - 0.48 * sy) + 26 + (n - 0.5) * 14
    g = 34 * (1.0 - 0.40 * sx) * (1.0 - 0.40 * sy) + 18 + (n - 0.5) * 8
    b = 36 * (1.0 - 0.40 * sx) * (1.0 - 0.40 * sy) + 20 + (n - 0.5) * 8
    # Fine cream accent thread
    acc = (((np.abs(gx - 0.76) < 0.018) | (np.abs(gy - 0.76) < 0.018))).astype(np.float32)
    r = r * (1.0 - 0.6 * acc) + 225 * 0.6 * acc
    g = g * (1.0 - 0.6 * acc) + 210 * 0.6 * acc
    b = b * (1.0 - 0.6 * acc) + 185 * 0.6 * acc
    save_rgb(np.stack([r, g, b], axis=-1), "flannel_plaid_albedo.png")
    print("Generated flannel_plaid_albedo.png")

if __name__ == "__main__":
    make_plywood_ramp()
    make_scuffed_concrete()
    make_shack_shingles()
    make_chalkboard()
    make_bark()
    make_flannel()
    print("ALL_FABLE_TEXTURES_OK")
