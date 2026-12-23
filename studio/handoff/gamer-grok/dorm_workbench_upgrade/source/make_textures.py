#!/usr/bin/env python3
# Dec 16 dorm workbench kit: 100% procedural, original textures (numpy + PIL). No external images.
import numpy as np, os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
OUT = sys.argv[1] if len(sys.argv) > 1 else 'tex'
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1216)

def noise(h, w, cell, seed=0, oct=4, persist=0.5, stretch=(1, 1)):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(oct):
        ch = max(2, int(h / (cell * stretch[0]) * 2 ** o) + 2); cw = max(2, int(w / (cell * stretch[1]) * 2 ** o) + 2)
        g = r.random((ch, cw))
        z = ndi.zoom(g, (h / (ch - 1) * 1.0001, w / (cw - 1) * 1.0001), order=3, mode='wrap')[:h, :w]
        out += z * amp; tot += amp; amp *= persist
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-9)

def normal_from_height(hgt, strength=4.0):
    gy, gx = np.gradient(hgt)
    nx = -gx * strength; ny = gy * strength; nz = np.ones_like(hgt)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / l, ny / l, nz / l], -1)
    return Image.fromarray(((n * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8))

def orm(rough, metal=0.0, ao=None):
    h, w = rough.shape
    a = np.ones((h, w)) if ao is None else ao
    m = np.full((h, w), metal) if np.isscalar(metal) else metal
    return Image.fromarray((np.stack([a, rough, m], -1) * 255).clip(0, 255).astype(np.uint8))

def rgb(arr):
    return Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8))

def lerpc(c0, c1, t):
    c0 = np.array(c0) / 255.0; c1 = np.array(c1) / 255.0
    return c0[None, None, :] * (1 - t[..., None]) + c1[None, None, :] * t[..., None]

def save(name, alb, rough, hgt, nstr=3.0, metal=0.0, ao=None, jpg=True):
    rgb(alb).save(f'{OUT}/{name}_albedo.' + ('jpg' if jpg else 'png'), quality=90)
    orm(rough, metal, ao).save(f'{OUT}/{name}_orm.png')
    normal_from_height(hgt, nstr).save(f'{OUT}/{name}_normal.png')
    print('tex', name, alb.shape)

# ---------- weathered oak (planks run along U) ----------
def wood(name, S, base0, base1, planks=4, seed=1, wear=0.35):
    h = w = S
    y = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); x = np.ones((h, 1)) * np.linspace(0, 1, w)[None, :]
    plank = np.floor(y * planks); py_ = y * planks - plank
    warp = noise(h, w, 64, seed, 3, stretch=(0.4, 6)) * 2.2
    rings = 0.5 + 0.5 * np.sin((py_ * 9 + warp * 3 + plank * 1.7 + 0.6 * np.sin(x * 6.28 * (1 + plank * 0.3))) * 6.28)
    rings = rings ** 2.2
    fib = noise(h, w, 6, seed + 3, 3, stretch=(0.15, 14))
    blot = noise(h, w, 160, seed + 5, 4)
    t = 0.55 * rings + 0.3 * fib + 0.25 * blot + (np.sin(plank * 12.9898) * 43758.5 % 1) * 0.25
    t = (t - t.min()) / (t.max() - t.min())
    alb = lerpc(base0, base1, t)
    gap = np.minimum(py_, 1 - py_)
    seam = np.clip(gap * planks * 70, 0, 1)
    seam = seam ** 0.6
    alb *= (0.45 + 0.55 * seam)[..., None]
    knots = noise(h, w, 40, seed + 9, 2) > 0.93
    alb *= np.where(knots, 0.7, 1.0)[..., None]
    wearm = (noise(h, w, 90, seed + 11, 4) > (1 - wear)) * 0.08
    alb = alb + wearm[..., None] * 0.6
    ao = 0.75 + 0.25 * seam
    rough = 0.55 + 0.3 * fib - 0.12 * wearm * 5 + 0.1 * (1 - seam)
    hgt = rings * 0.25 + fib * 0.5 - (1 - seam) * 1.2 + blot * 0.2
    save(name, alb.clip(0, 1), rough.clip(0.25, 0.95), ndi.gaussian_filter(hgt, 0.7), 5.0, 0.0, ao)

wood('oak_weathered', 1024, (92, 60, 36), (176, 128, 82), planks=4, seed=1)
wood('oak_warm', 1024, (110, 66, 34), (196, 132, 76), planks=1, seed=7, wear=0.15)
wood('floor_dark_oak', 1024, (52, 33, 21), (118, 78, 48), planks=6, seed=21, wear=0.1)

# ---------- pegboard panel: warm hardboard, 24 x 16 holes over 1.2 x 0.8 m ----------
def pegboard():
    W, H = 1536, 1024; nx_, ny_ = 24, 16
    base = noise(H, W, 40, 31, 4)
    fib = noise(H, W, 5, 32, 2, stretch=(0.5, 3))
    alb = lerpc((176, 124, 76), (214, 166, 112), 0.6 * base + 0.4 * fib)
    yy, xx = np.mgrid[0:H, 0:W]
    px = W / nx_; py_ = H / ny_
    dx = (xx % px) - px / 2; dy = (yy % py_) - py_ / 2
    d = np.sqrt(dx * dx + dy * dy); R = px * 0.17
    hole = np.clip((R - d) / 1.5, 0, 1)
    rim = np.clip(1 - np.abs(d - R - 2.5) / 3.0, 0, 1)
    inner = np.clip((R - d) / R, 0, 1)
    alb = alb * (1 - hole[..., None] * 0.92) * (1 - rim[..., None] * 0.18)
    alb[..., :] += (hole * (0.04 + 0.06 * (dy / R).clip(-1, 1).clip(0, 1)))[..., None] * 0.5
    ao = (1 - hole * 0.9) * (1 - rim * 0.25)
    rough = 0.72 + 0.1 * fib + 0.2 * hole
    hgt = fib * 0.15 + base * 0.1 - hole * 2.5 + rim * 0.15
    save('pegboard', alb.clip(0, 1), rough.clip(0, 1), ndi.gaussian_filter(hgt, 0.8), 6.0, 0.0, ao)
pegboard()

# ---------- green self-healing cutting mat (A3-ish, 0.45 x 0.30 m) ----------
def cutmat():
    W, H = 1536, 1024
    img = Image.new('RGB', (W, H), (38, 104, 78)); d = ImageDraw.Draw(img)
    mm = W / 450.0
    for i in range(0, 451, 10):
        x = int(i * mm); d.line([(x, 0), (x, H)], fill=(196, 226, 212), width=2 if i % 50 else 3)
    for j in range(0, 301, 10):
        y = int(j * mm); d.line([(0, y), (W, y)], fill=(196, 226, 212), width=2 if j % 50 else 3)
    for i in range(0, 451, 1):   # edge ticks
        x = int(i * mm); L = 18 if i % 10 == 0 else (12 if i % 5 == 0 else 7)
        d.line([(x, 0), (x, L)], fill=(230, 245, 236), width=1); d.line([(x, H - L), (x, H)], fill=(230, 245, 236), width=1)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
    except Exception:
        f = ImageFont.load_default()
    for i in range(10, 450, 10):
        d.text((int(i * mm) + 3, 22), str(i // 10), fill=(225, 240, 232), font=f)
    for j in range(10, 300, 10):
        d.text((4, int(j * mm) + 2), str(j // 10), fill=(225, 240, 232), font=f)
    for a in (30, 45, 60):   # angle guides
        r = math.radians(a); d.line([(0, H), (int(H / math.tan(r)), 0)], fill=(170, 210, 190), width=2)
    a = np.asarray(img).astype(float) / 255
    n = noise(H, W, 30, 41, 4)
    a *= (0.9 + 0.12 * n)[..., None]
    sc = np.zeros((H, W)); im2 = Image.new('L', (W, H), 0); d2 = ImageDraw.Draw(im2)
    r2 = np.random.default_rng(5)
    for k in range(60):   # knife scores
        x0, y0 = r2.random() * W, r2.random() * H; ang = r2.random() * 6.28; L = 40 + r2.random() * 260
        d2.line([(x0, y0), (x0 + math.cos(ang) * L, y0 + math.sin(ang) * L)], fill=int(90 + r2.random() * 120), width=1)
    sc = np.asarray(im2).astype(float) / 255
    a = a * (1 - sc[..., None] * 0.25) + sc[..., None] * 0.05
    rough = 0.62 + 0.15 * n + sc * 0.2
    hgt = n * 0.2 - sc * 1.0
    save('cutting_mat', a.clip(0, 1), rough, hgt, 3.0)
cutmat()

# ---------- book spread: Harbor Gulls, original gull sketches + text ----------
def gull_sketch(d, cx, cy, s, col=(60, 58, 54), w=3, flying=False):
    if flying:
        d.arc([cx - 2 * s, cy - s, cx, cy + s], 200, 340, fill=col, width=w)
        d.arc([cx, cy - s, cx + 2 * s, cy + s], 200, 340, fill=col, width=w)
        return
    d.ellipse([cx - 1.6 * s, cy - 0.55 * s, cx + 1.2 * s, cy + 0.6 * s], outline=col, fill=(226, 224, 218), width=w)   # body
    d.ellipse([cx + 0.8 * s, cy - 1.15 * s, cx + 1.6 * s, cy - 0.35 * s], outline=col, fill=(232, 230, 224), width=w)  # head
    d.polygon([(cx + 1.55 * s, cy - 0.8 * s), (cx + 2.2 * s, cy - 0.68 * s), (cx + 1.55 * s, cy - 0.6 * s)], outline=col, fill=(214, 170, 60))
    d.ellipse([cx + 1.15 * s, cy - 0.9 * s, cx + 1.28 * s, cy - 0.78 * s], fill=col)              # eye
    d.polygon([(cx - 1.4 * s, cy - 0.3 * s), (cx + 0.6 * s, cy - 0.4 * s), (cx - 2.3 * s, cy + 0.2 * s)], outline=col, fill=(150, 156, 164))  # wing
    d.line([(cx - 0.2 * s, cy + 0.55 * s), (cx - 0.3 * s, cy + 1.3 * s)], fill=col, width=w)
    d.line([(cx + 0.3 * s, cy + 0.55 * s), (cx + 0.35 * s, cy + 1.3 * s)], fill=col, width=w)
    for k in range(10):   # hatching
        d.line([(cx - 1.2 * s + k * 0.2 * s, cy + 0.35 * s), (cx - 1.0 * s + k * 0.2 * s, cy + 0.05 * s)], fill=(120, 116, 108), width=1)

def pages():
    W, H = 2048, 1024
    paper = noise(H, W, 30, 51, 4)
    a = lerpc((228, 220, 198), (246, 240, 224), paper)
    img = rgb(a); d = ImageDraw.Draw(img)
    try:
        fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 44)
        ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 24)
        fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 20)
    except Exception:
        fb = ft = fs = ImageFont.load_default()
    # left page: big plate + caption
    d.text((110, 70), 'Plate III', font=fs, fill=(90, 80, 70))
    d.rectangle([110, 120, 930, 640], outline=(120, 110, 96), width=2)
    d.rectangle([112, 122, 928, 638], fill=(200, 210, 214))
    d.rectangle([112, 470, 928, 638], fill=(150, 170, 182))
    gull_sketch(d, 480, 380, 120, w=9)
    gull_sketch(d, 760, 200, 40, w=6, flying=True); gull_sketch(d, 230, 230, 28, w=6, flying=True)
    d.line([(150, 560), (890, 560)], fill=(110, 104, 96), width=2)   # pier
    for k in range(8):
        d.line([(170 + k * 100, 560), (170 + k * 100, 630)], fill=(110, 104, 96), width=3)
    d.text((110, 670), 'Harbor gull, adult, at rest on the ferry pier.', font=fs, fill=(70, 64, 58))
    words = ('loud clever never sorry watches ferry chip stand you long laugh means food short yelp rival silence '
             'already behind flat roofs harbor prime real estate lamp tops nobody looking grey mantle pink legs yellow bill red spot').split()
    r = np.random.default_rng(3)
    def para(x0, y0, x1, y1, step=34):
        y = y0
        while y < y1:
            x = x0
            while x < x1 - 60:
                wd = words[r.integers(len(words))]
                tw = d.textlength(wd + ' ', font=ft)
                if x + tw > x1: break
                d.text((x, y), wd, font=ft, fill=(38, 34, 30)); x += tw
            y += step
    para(110, 720, 930, 960)
    # right page: title + text + small study
    d.text((1130, 70), 'HARBOR GULLS', font=fb, fill=(40, 38, 36))
    d.text((1130, 130), 'A Field Guide  ·  Chapter 2: Calls', font=fs, fill=(90, 80, 70))
    para(1130, 200, 1940, 520)
    d.rectangle([1130, 550, 1560, 900], outline=(120, 110, 96), width=2)
    d.rectangle([1132, 552, 1558, 898], fill=(206, 214, 216))
    gull_sketch(d, 1330, 720, 70, w=7)
    para(1600, 560, 1940, 900)
    d.text((1000 - 40, 980), '24', font=fs, fill=(90, 80, 70)); d.text((1048 + 20, 980), '25', font=fs, fill=(90, 80, 70))
    a = np.asarray(img).astype(float) / 255
    x = np.linspace(-1, 1, W)[None, :]
    gutter = 1 - 0.35 * np.exp(-(x / 0.05) ** 2)   # spine shadow
    edge = 1 - 0.12 * (np.abs(x) > 0.97)
    a *= (gutter * edge)[..., None]
    rgb(a).save(f'{OUT}/book_spread_albedo.jpg', quality=92)
    # single loose page (the turning page): right-page layout, other chapter
    pg = Image.new('RGB', (1024, 1024)); pg.paste(rgb(lerpc((232, 224, 204), (248, 242, 228), noise(1024, 1024, 30, 52, 4))), (0, 0))
    d = ImageDraw.Draw(pg); r = np.random.default_rng(9)
    d.text((90, 70), '3. Nests on Roofs', font=fb, fill=(40, 38, 36))
    d.rectangle([90, 160, 930, 600], fill=(204, 212, 216))
    gull_sketch(d, 420, 420, 95, w=8); gull_sketch(d, 760, 250, 36, w=6, flying=True)
    y = 640
    while y < 960:
        xx = 90
        while xx < 920:
            wd = words[r.integers(len(words))]; tw = d.textlength(wd + ' ', font=ft)
            if xx + tw > 940: break
            d.text((xx, y), wd, font=ft, fill=(52, 48, 44)); xx += tw
        y += 34
    pg.save(f'{OUT}/book_page_albedo.jpg', quality=92)
    print('tex pages')
pages()

# ---------- book cover cloth (navy) ----------
c = noise(256, 256, 3, 61, 2)
rgb(lerpc((30, 42, 64), (50, 66, 92), c)).save(f'{OUT}/book_cover_albedo.jpg', quality=90)

# ---------- generic woven fabric (light grey, tinted per material) ----------
def fabric(name, S, seed, period=6, nstr=3.0, fuzz=0.3, base=(200, 200, 200), base1=(235, 235, 235)):
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    warp = np.sin(xx / period * math.pi) ** 2; weft = np.sin(yy / period * math.pi) ** 2
    checker = ((np.floor(xx / period) + np.floor(yy / period)) % 2)
    weave = np.where(checker > 0, warp, weft)
    n = noise(S, S, 50, seed, 4); f = noise(S, S, 4, seed + 1, 2)
    t = 0.55 * weave + 0.25 * n + fuzz * f
    alb = lerpc(base, base1, (t - t.min()) / (t.max() - t.min()))
    rough = 0.85 + 0.1 * f
    save(name, alb, rough.clip(0, 1), weave * 0.6 + f * 0.3, nstr)
fabric('fabric_weave', 512, 71)
fabric('rug_weave', 1024, 81, period=10, nstr=5.0, fuzz=0.45)

# ---------- kraft cardboard + tape ----------
S = 512
n = noise(S, S, 60, 91, 4); fl = noise(S, S, 3, 92, 2, stretch=(1, 0.2))
corr = 0.5 + 0.5 * np.sin(np.linspace(0, S / 5 * math.pi, S))[None, :] * np.ones((S, 1))
alb = lerpc((150, 108, 66), (196, 152, 102), 0.6 * n + 0.4 * fl)
save('cardboard', alb, (0.88 + 0.08 * fl).clip(0, 1), corr * 0.15 + fl * 0.3, 2.0)

# ---------- warm plaster ----------
S = 1024
n1 = noise(S, S, 120, 101, 5); n2 = noise(S, S, 8, 102, 3)
alb = lerpc((196, 178, 152), (226, 212, 188), 0.7 * n1 + 0.3 * n2)
save('plaster_warm', alb, (0.88 + 0.1 * n2).clip(0, 1), n2 * 0.8 + n1 * 0.3, 2.5)

# ---------- leatherette (camera grip / notebook) ----------
S = 256
n = noise(S, S, 3, 111, 3)
save('leatherette', lerpc((22, 22, 24), (40, 40, 44), n), (0.6 + 0.2 * n).clip(0, 1), n, 3.0)
print('done')
