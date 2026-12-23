#!/usr/bin/env python3
"""Original procedural PBR textures for the Harbor End articulated skateboard presets.
100% generated from scratch (numpy/PIL) - no third-party assets."""
import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = "/workspace/husky-skate-meshes/textures"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1217)

def font(sz, bold=True):
    cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
             "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, sz)
    return ImageFont.load_default()

def noise(h, w, scale=8):
    small = rng.random((max(2, h // scale), max(2, w // scale)))
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0

# ---------------- grip tape ----------------
def grip():
    S = 512
    n = rng.random((S, S)).astype(np.float32)
    base = 0.055 + 0.05 * n + 0.02 * noise(S, S, 32)
    alb = np.stack([base * 0.98, base, base * 1.05], -1)
    Image.fromarray((np.clip(alb, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/grip_albedo.png")
    # normal from granular height
    hgt = 0.6 * n + 0.4 * rng.random((S, S)).astype(np.float32)
    gy, gx = np.gradient(hgt)
    st = 2.2
    nx, ny, nz = -gx * st, gy * st, np.ones_like(gx)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrm = np.stack([nx / l, ny / l, nz / l], -1) * 0.5 + 0.5
    Image.fromarray((nrm * 255).astype(np.uint8)).save(f"{OUT}/grip_normal.png")

# ---------------- maple ply edge ----------------
def ply():
    W, H = 512, 64
    img = np.zeros((H, W, 3), np.float32)
    cols = [(0.80, 0.62, 0.40), (0.70, 0.51, 0.31), (0.83, 0.66, 0.44), (0.66, 0.47, 0.28),
            (0.80, 0.62, 0.40), (0.72, 0.53, 0.33), (0.82, 0.64, 0.42)]
    band = H / 7.0
    grain = noise(H, W, 4)
    streak = noise(H, W, 64)
    for y in range(H):
        k = min(6, int(y / band))
        c = np.array(cols[k])
        edge = abs((y % band) - 0.0) < 1.2
        for x in range(W):
            v = c * (0.92 + 0.12 * grain[y, x]) * (0.95 + 0.08 * streak[y, x])
            if edge:
                v *= 0.62
            img[y, x] = v
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/ply_albedo.png")

# ---------------- deck bottom graphics ----------------
def deck_outline_mask(W, H):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([4, 4, W - 5, H - 5], radius=int(W * 0.46), fill=255)
    return m

def wood_bg(W, H, tint):
    g = noise(H, W, 3)
    streak = np.asarray(Image.fromarray((rng.random((H, 6)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255.0
    img = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        img[..., i] = tint[i] * (0.86 + 0.10 * g + 0.10 * streak)
    return img

def centered(d, xy, text, f, fill, stroke=None, sw=0):
    d.text(xy, text, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)

def stiff_graphic():
    # image: x = across deck width, y = along length; top of image = nose
    W, H = 512, 1536
    bg = wood_bg(W, H, (0.20, 0.23, 0.28))   # dark slate stain
    im = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    amber = (214, 132, 48); cream = (236, 226, 200); slate = (40, 46, 56); red = (150, 36, 34)
    # pinstripe border
    d.rounded_rectangle([26, 26, W - 27, H - 27], radius=int(W * 0.42), outline=amber, width=8)
    d.rounded_rectangle([42, 42, W - 43, H - 43], radius=int(W * 0.40), outline=cream, width=3)
    cx = W // 2
    # lighthouse (center)
    top, bot = 560, 1000
    # light beam rays
    for ang in (-28, -14, 14, 28):
        a = math.radians(ang - 90)
        pass
    d.polygon([(cx - 26, top + 40), (60, top - 60), (60, top + 30)], fill=(226, 170, 80))
    d.polygon([(cx + 26, top + 40), (W - 60, top - 60), (W - 60, top + 30)], fill=(226, 170, 80))
    # tower with stripes
    d.polygon([(cx - 62, bot), (cx - 40, top + 70), (cx + 40, top + 70), (cx + 62, bot)], fill=cream, outline=slate)
    for i, yy in enumerate(range(top + 90, bot - 20, 80)):
        if i % 2 == 0:
            t0 = (yy - (top + 70)) / (bot - top - 70); t1 = (yy + 40 - (top + 70)) / (bot - top - 70)
            w0 = 40 + 22 * t0; w1 = 40 + 22 * t1
            d.polygon([(cx - w0, yy), (cx + w0, yy), (cx + w1, yy + 40), (cx - w1, yy + 40)], fill=red)
    # lamp room + roof
    d.rectangle([cx - 44, top + 22, cx + 44, top + 72], fill=(250, 214, 120), outline=slate, width=4)
    d.polygon([(cx - 54, top + 22), (cx, top - 30), (cx + 54, top + 22)], fill=slate)
    d.rectangle([cx - 3, top - 50, cx + 3, top - 28], fill=slate)
    # gallery rail
    d.rectangle([cx - 58, top + 70, cx + 58, top + 82], fill=slate)
    # rocks
    d.polygon([(cx - 150, bot + 30), (cx - 100, bot - 20), (cx - 30, bot + 5), (cx + 40, bot - 30), (cx + 120, bot), (cx + 160, bot + 30)], fill=(70, 76, 86))
    # coastal pines flanking
    def pine(x, ybase, h, col):
        d.rectangle([x - 6, ybase - h * 0.18, x + 6, ybase], fill=(92, 60, 36))
        for k in range(4):
            yy = ybase - h * 0.15 - k * h * 0.2
            wdt = h * (0.34 - k * 0.06)
            d.polygon([(x - wdt, yy), (x, yy - h * 0.34), (x + wdt, yy)], fill=col)
    for (px, py, ph) in [(110, 520, 170), (400, 520, 170), (90, 1090, 150), (420, 1090, 150), (150, 1140, 120), (365, 1140, 120)]:
        pine(px, py, ph, (34, 78, 62))
    # wave lines under rocks
    for k in range(3):
        yy = bot + 60 + k * 26
        pts = [(x, yy + 8 * math.sin(x / 28.0 + k)) for x in range(70, W - 70, 6)]
        d.line(pts, fill=cream if k != 1 else amber, width=5)
    # text
    centered(d, (cx, 250), "HARBOR END", font(64), cream, stroke=slate, sw=4)
    centered(d, (cx, 330), "SKATE CO.", font(40), amber)
    centered(d, (cx, 1260), "LIGHTHOUSE", font(60), cream, stroke=slate, sw=3)
    centered(d, (cx, 1330), "COASTAL PINES", font(44), amber)
    centered(d, (cx, 1420), "STIFF  ·  95A", font(40), cream)
    im = im.filter(ImageFilter.SMOOTH)
    im.save(f"{OUT}/deck_graphic_stiff.png")

def soft_graphic():
    W, H = 512, 1536
    bg = wood_bg(W, H, (0.78, 0.62, 0.42))  # natural maple stain
    im = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    teal = (32, 150, 146); deep = (18, 84, 96); coral = (236, 112, 92); cream = (250, 240, 214); amber = (240, 170, 70)
    cx = W // 2
    # sunset sky bands near nose
    d.rounded_rectangle([26, 26, W - 27, H - 27], radius=int(W * 0.42), outline=teal, width=8)
    # sun
    d.ellipse([cx - 120, 400, cx + 120, 640], fill=amber)
    d.ellipse([cx - 92, 428, cx + 92, 612], fill=(250, 206, 110))
    for k in range(4):
        yy = 660 + k * 22
        d.line([(80, yy), (W - 80, yy)], fill=coral if k % 2 == 0 else amber, width=6)
    # big sunset wave curling
    wave = []
    for x in range(60, W - 60, 4):
        t = (x - 60) / (W - 120)
        wave.append((float(x), 900 - 150 * math.sin(t * math.pi) ** 1.4))
    poly = wave + [(W - 60, 1080), (60, 1080)]
    d.polygon(poly, fill=teal)
    # curl foam
    d.arc([cx + 40, 720, cx + 230, 900], start=200, end=30, fill=cream, width=16)
    inner = []
    for x in range(60, W - 60, 4):
        t = (x - 60) / (W - 120)
        inner.append((float(x), 960 - 90 * max(0.0, math.sin(t * math.pi + 0.6)) ** 1.2))
    d.polygon(inner + [(W - 60, 1080), (60, 1080)], fill=deep)
    # ferry boat
    fy = 990
    d.polygon([(cx - 150, fy), (cx + 160, fy), (cx + 120, fy + 60), (cx - 120, fy + 60)], fill=cream, outline=deep)
    d.rectangle([cx - 100, fy - 50, cx + 100, fy], fill=cream, outline=deep, width=3)
    d.rectangle([cx - 70, fy - 90, cx + 70, fy - 50], fill=(226, 236, 232), outline=deep, width=3)
    for wx in range(cx - 88, cx + 80, 30):
        d.rectangle([wx, fy - 38, wx + 18, fy - 16], fill=deep)
    for wx in range(cx - 58, cx + 50, 30):
        d.rectangle([wx, fy - 82, wx + 16, fy - 60], fill=teal)
    d.rectangle([cx + 20, fy - 130, cx + 40, fy - 90], fill=coral)
    # water lines
    for k in range(3):
        yy = 1100 + k * 24
        pts = [(x, yy + 7 * math.sin(x / 26.0 + k * 1.3)) for x in range(70, W - 70, 6)]
        d.line(pts, fill=teal if k != 1 else coral, width=5)
    centered(d, (cx, 230), "HARBOR END", font(64), deep, stroke=cream, sw=4)
    centered(d, (cx, 310), "CRUISER CLUB", font(40), coral)
    centered(d, (cx, 1250), "OLYMPIC FERRY", font(58), deep, stroke=cream, sw=3)
    centered(d, (cx, 1320), "SUNSET WAVE", font(46), coral)
    centered(d, (cx, 1415), "SOFT  ·  82A", font(40), deep)
    im = im.filter(ImageFilter.SMOOTH)
    im.save(f"{OUT}/deck_graphic_soft.png")

grip(); ply(); stiff_graphic(); soft_graphic()
print("textures ok", sorted(os.listdir(OUT)))
