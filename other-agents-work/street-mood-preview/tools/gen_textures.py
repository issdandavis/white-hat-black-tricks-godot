
# Harbor End street kit - original procedural textures (PIL + numpy). No third-party assets.
import numpy as np, json, math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT = os.path.join(os.path.dirname(__file__), '..', 'textures'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7); random.seed(7)

def fbm(h, w, octaves=5, base=4, seed=0, tile=True):
    r = np.random.default_rng(seed); acc = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2**o
        g = r.random((n, n * w // h + 1 if not tile else n * w // h))
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * (np.asarray(img) / 255.0); tot += amp; amp *= 0.5
    return acc / tot

def save(a, name):
    a = np.clip(a, 0, 1); Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(OUT, name), optimize=True)

def normal_from_height(hm, strength=4.0):
    dx = np.roll(hm, -1, 1) - np.roll(hm, 1, 1); dy = np.roll(hm, -1, 0) - np.roll(hm, 1, 0)
    n = np.dstack([-dx * strength, dy * strength, np.ones_like(hm)])
    n /= np.linalg.norm(n, axis=2, keepdims=True); return n * 0.5 + 0.5

def col(hexs): return np.array([int(hexs[i:i+2], 16) / 255 for i in (1, 3, 5)])

# ---------- blossom atlas (2x2 tiles of flower clusters, alpha) ----------
def flower(d, cx, cy, r, c_petal, c_center, rot):
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        d.ellipse([px - r * 0.52, py - r * 0.52, px + r * 0.52, py + r * 0.52], fill=c_petal)
    d.ellipse([cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22], fill=c_center)

def cluster_tile(S, palette, leaf=(0.33, 0.42, 0.2), seed=1, nflow=420, fr=(9, 16), leaves=40, shape='blob'):
    R = random.Random(seed)
    img = Image.new('RGBA', (S * 2, S * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    C = S  # supersampled x2
    # irregular blob mask: several overlapping lobes
    lobes = [(C + R.uniform(-0.35, 0.35) * C, C + R.uniform(-0.3, 0.35) * C, R.uniform(0.35, 0.55) * C) for _ in range(6)]
    def inside(x, y):
        return any((x - lx) ** 2 + (y - ly) ** 2 < lr ** 2 for lx, ly, lr in lobes)
    for _ in range(leaves):
        x, y = R.uniform(0.15, 1.85) * C, R.uniform(0.15, 1.85) * C
        if not inside(x, y): continue
        a = R.uniform(0, math.pi); L = R.uniform(28, 46); W = L * 0.42
        pts = [(x + math.cos(a + t) * L * (1 if i % 2 == 0 else 0.4), y + math.sin(a + t) * L * (1 if i % 2 == 0 else 0.4)) for i, t in enumerate([0, 1.2, math.pi, math.pi + 1.2])]
        g = tuple(int(255 * max(0, min(1, v * R.uniform(0.8, 1.15)))) for v in leaf)
        d.polygon(pts, fill=g + (255,))
    cnt = 0
    while cnt < nflow:
        x, y = R.uniform(0.05, 1.95) * C, R.uniform(0.05, 1.95) * C
        if not inside(x, y): continue
        cnt += 1
        # darker flowers drawn first (deeper in cluster), lighter on top
        p = palette[min(len(palette) - 1, int(cnt / nflow * len(palette) + R.uniform(-0.6, 0.6)))]
        v = R.uniform(0.85, 1.08)
        c = tuple(int(255 * max(0, min(1, p[i] * v))) for i in range(3)) + (255,)
        cc = (int(255 * 0.75), int(255 * 0.33), int(255 * 0.38), 255)
        flower(d, x, y, R.uniform(*fr) * 2, c, cc, R.uniform(0, 6.28))
    img = img.resize((S, S), Image.LANCZOS)
    a = np.asarray(img).astype(np.float32) / 255
    # crisp alpha (premult-ish edge clean) + subtle shading toward bottom of the cluster
    rgb = a[..., :3]; al = a[..., 3]
    yy = np.linspace(1.05, 0.8, S)[:, None]
    rgb = rgb * yy[..., None]
    out = np.dstack([rgb, (al > 0.5).astype(np.float32) * 0.0 + np.clip((al - 0.35) * 3, 0, 1)])
    # bleed colour into transparent texels to avoid dark fringes with mipmaps
    m = out[..., 3] > 0.05
    bl = Image.fromarray((rgb * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    blv = np.asarray(bl) / 255.0
    norm = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))) / 255.0
    fill = np.where(norm[..., None] > 0.01, blv / np.maximum(norm[..., None], 0.01), rgb)
    rgb2 = np.where(m[..., None], rgb, np.clip(fill, 0, 1))
    return np.dstack([rgb2, out[..., 3]])

def atlas(tiles, name):
    S = tiles[0].shape[0]; A = np.zeros((S * 2, S * 2, 4))
    A[:S, :S] = tiles[0]; A[:S, S:] = tiles[1]; A[S:, :S] = tiles[2]; A[S:, S:] = tiles[3]
    Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name), optimize=True)

pinks = [[col('#C9688E'), col('#E58FB0'), col('#F4B3CB'), col('#FBD6E3')],
         [col('#D9779A'), col('#F0A2BF'), col('#F8C6D7'), col('#FFE8F0')],
         [col('#B85480'), col('#DA7FA6'), col('#EDA3C1'), col('#F7C8DA')],
         [col('#E6A1BC'), col('#F5C2D4'), col('#FDE0EA'), col('#FFF4F8')]]
atlas([cluster_tile(512, pinks[i], seed=11 + i, leaves=18 + 8 * (i % 2)) for i in range(4)], 'blossom_atlas.png')

shrub = [[col('#7A2F6E'), col('#A8468E'), col('#C966A8'), col('#E294C5')],     # magenta-purple rhodo
         [col('#B03D6A'), col('#D45C8A'), col('#EC86AA'), col('#F6B4CB')],     # pink azalea
         [col('#5E3C86'), col('#7C55A6'), col('#9C78C2'), col('#BFA2DA')],     # lavender
         [col('#1F3A1E'), col('#2C4E27'), col('#3B6131'), col('#4C7540')]]     # leaf-only clump
tiles = [cluster_tile(512, shrub[i], leaf=(0.16, 0.27, 0.13), seed=31 + i, nflow=260 if i < 3 else 0, fr=(10, 18), leaves=150 if i < 3 else 420) for i in range(4)]
atlas(tiles, 'shrub_atlas.png')

# ---------- bark with moss (cherry: horizontal lenticels) ----------
S = 512
h = fbm(S, S, 6, 4, 3) * 0.6 + fbm(S, S, 3, 32, 4) * 0.4
x = np.linspace(0, 1, S)[None, :]
fur = 0.5 + 0.5 * np.sin((x * 9 + fbm(S, S, 3, 4, 5) * 1.6) * 2 * math.pi)
hm = h * 0.6 + fur * 0.4
lent = np.zeros((S, S))
R = random.Random(4)
li = Image.new('L', (S, S), 0); dl = ImageDraw.Draw(li)
for _ in range(240):
    cx, cy = R.uniform(0, S), R.uniform(0, S); w = R.uniform(8, 26)
    dl.ellipse([cx - w, cy - 1.6, cx + w, cy + 1.6], fill=255)
lent = np.asarray(li.filter(ImageFilter.GaussianBlur(0.8))) / 255.0
moss = np.clip((fbm(S, S, 5, 3, 9) - 0.5) * 4.0, 0, 1)
bark = col('#3B302B') * (0.65 + 0.5 * hm[..., None])
bark = bark * (1 - 0.35 * lent[..., None]) + col('#7A6A5C') * 0.25 * lent[..., None]
mosscol = col('#4E6A2C') * (0.7 + 0.5 * fbm(S, S, 4, 32, 12)[..., None])
alb = bark * (1 - moss[..., None]) + mosscol * moss[..., None]
save(alb, 'bark_moss.png')
nm = normal_from_height(hm * 0.8 - lent * 0.3 + moss * 0.15, 6.0); save(nm, 'bark_moss_n.png')

# ---------- basalt rock & moss ----------
h = fbm(S, S, 6, 4, 21); cr = np.abs(fbm(S, S, 4, 8, 22) - 0.5) < 0.007
rock = col('#6E6C66') * (0.62 + 0.6 * h[..., None])
lich = (fbm(S, S, 3, 32, 23) > 0.68)[..., None]
rock = np.where(lich, rock * 0.6 + col('#9A9A7A') * 0.4, rock)
rock = np.where(cr[..., None], rock * 0.72, rock)
save(rock, 'rock_basalt.png'); save(normal_from_height(h - cr * 0.3, 5.0), 'rock_basalt_n.png')
mh = fbm(S, S, 6, 8, 31)
moss = col('#3B5222') * (0.6 + 0.6 * mh[..., None]) + col('#6E7A2A') * 0.18 * (fbm(S, S, 3, 32, 32)[..., None] > 0.6)
save(moss, 'moss.png'); save(normal_from_height(mh, 7.0), 'moss_n.png')

# ---------- terracotta brick curb ----------
a = np.zeros((S, S, 3)); hb = np.zeros((S, S))
rows = 8; bw = S / 4
base = fbm(S, S, 5, 8, 41)
for r_ in range(rows):
    y0, y1 = int(r_ * S / rows), int((r_ + 1) * S / rows)
    off = (bw / 2) * (r_ % 2)
    for c_ in range(-1, 5):
        x0 = int(c_ * bw + off); x1 = int(x0 + bw)
        tint = col('#A2563A') * R.uniform(0.75, 1.15) + R.uniform(-0.04, 0.04)
        xs, xe = max(0, x0 + 3), min(S, x1 - 3)
        if xe <= xs: continue
        a[y0 + 3:y1 - 3, xs:xe] = tint; hb[y0 + 3:y1 - 3, xs:xe] = 1
mortar = col('#8E8778')
a = np.where(hb[..., None] > 0, a * (0.75 + 0.45 * base[..., None]), mortar * (0.7 + 0.4 * base[..., None]))
grime = np.clip(np.linspace(-0.2, 0.6, S)[:, None] + (fbm(S, S, 4, 4, 42) - 0.5), 0, 1)
a = a * (1 - 0.35 * grime[..., None]) + col('#3F5022') * 0.2 * grime[..., None] * (1 - hb[..., None])
save(a, 'brick_curb.png'); save(normal_from_height(np.asarray(Image.fromarray((hb * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float) / 255.0 * 0.6 + base * 0.3, 5.0), 'brick_curb_n.png')

# ---------- concrete ----------
h = fbm(S, S, 6, 8, 51)
conc = col('#8D8A84') * (0.8 + 0.35 * h[..., None])
spots = (fbm(S, S, 3, 32, 52) > 0.7)[..., None]
conc = np.where(spots, conc * 0.88, conc)
save(conc, 'concrete.png')

# ---------- lap siding (neutral, tinted per material) ----------
S2 = 512; boards = 12
y = np.arange(S2)[:, None] / S2 * boards
fy = y - np.floor(y)
shade = 0.72 + 0.32 * fy                     # each lap lit lighter at the bottom edge (overlap)
shade = np.where(fy > 0.93, 0.45, shade)
grain = fbm(S2, S2, 5, 4, 61) * 0.25 + fbm(S2, S2, 2, 64, 62) * 0.08
sid = np.ones((S2, S2, 3)) * (shade[..., None] * (0.86 + grain[..., None]))
peel = (fbm(S2, S2, 4, 8, 63) > 0.74)[..., None]
sid = np.where(peel, sid * 0.78 + np.array([0.5, 0.45, 0.4]) * 0.15, sid)
streak = np.clip(fbm(S2, S2, 3, 2, 64) - 0.45, 0, 1)[..., None] * np.linspace(0.3, 1.0, S2)[:, None, None]
sid = sid * (1 - 0.3 * streak)
save(sid * 0.95, 'siding_lap.png'); save(normal_from_height(fy * 0.6 + grain * 0.3, 4.0), 'siding_lap_n.png')

# ---------- weathered wood planks (porch deck/posts) ----------
x = np.arange(S2)[None, :] / S2 * 6
fx = x - np.floor(x)
g = fbm(S2, S2, 5, 2, 71) * 0.5 + 0.5 * np.sin((np.arange(S2)[:, None] / S2 * 40 + fbm(S2, S2, 3, 4, 72) * 8))
pl = col('#7A5A40') * (0.7 + 0.35 * g[..., None]) * np.where(fx > 0.96, 0.4, 1.0)[..., None]
save(pl, 'wood_planks.png'); save(normal_from_height(np.where(fx > 0.96, 0, 1) * 0.8 + g * 0.1, 4.0), 'wood_planks_n.png')

# ---------- corrugated metal (awning/roof), neutral ----------
x = np.arange(S2)[None, :] / S2 * 24 * 2 * math.pi
cor = 0.75 + 0.25 * np.sin(x) * np.ones((S2, 1))
rust = np.clip((fbm(S2, S2, 5, 4, 81) - 0.6) * 3, 0, 1) * np.linspace(0.2, 1, S2)[:, None]
cm = np.ones((S2, S2, 3)) * cor[..., None]
cm = cm * (1 - rust[..., None]) + col('#7A4A2A') * rust[..., None]
save(cm, 'corrugated.png'); save(normal_from_height(np.sin(x) * np.ones((S2, 1)) * 0.5, 2.0), 'corrugated_n.png')

# ---------- asphalt shingles ----------
y = np.arange(S2)[:, None] / S2 * 10; fy = y - np.floor(y)
xo = (np.arange(S2)[None, :] / S2 * 6 + 0.5 * (np.floor(y) % 2))
fx = xo - np.floor(xo)
sh = 0.55 + 0.35 * fy + fbm(S2, S2, 4, 32, 91) * 0.2
sh = np.where((fx < 0.03) | (fy > 0.95), 0.25, sh)
save(np.ones((S2, S2, 3)) * sh[..., None] * col('#55504C') / 0.6, 'roof_shingles.png')

# ---------- wood pole ----------
y = np.arange(256)[:, None]
pg = fbm(512, 256, 5, 4, 101)
pole = col('#5E4B3A') * (0.6 + 0.5 * pg[..., None]) * (0.85 + 0.15 * np.sin(np.arange(256)[None, :] / 256 * 60 + pg * 10))[..., None]
save(pole, 'wood_pole.png')

# ---------- window glow (warm interior w/ shelves, plants, mullions) ----------
W, H = 512, 512
im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
for yy in range(H):
    t = yy / H
    c = (int(255 * (1.0 - 0.25 * t)), int(255 * (0.78 - 0.30 * t)), int(255 * (0.46 - 0.24 * t)))
    d.line([(0, yy), (W, yy)], fill=c)
for k in range(4):   # shelves with goods
    yy = 140 + k * 80
    d.rectangle([20, yy, W - 20, yy + 8], fill=(70, 45, 30))
    xx = 26
    while xx < W - 40:
        w = random.randint(8, 26); hh = random.randint(20, 60)
        cc = random.choice([(120, 60, 50), (60, 80, 110), (150, 120, 70), (90, 110, 70), (180, 150, 120)])
        d.rectangle([xx, yy - hh, xx + w, yy], fill=cc); xx += w + random.randint(2, 8)
d.ellipse([W * 0.15, H * 0.02, W * 0.35, H * 0.1], fill=(255, 238, 200))
d.ellipse([W * 0.6, H * 0.02, W * 0.8, H * 0.1], fill=(255, 238, 200))
im = im.filter(ImageFilter.GaussianBlur(2.2)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 10], fill=(40, 34, 30)); d.rectangle([0, H - 10, W, H], fill=(40, 34, 30))
d.rectangle([0, 0, 10, H], fill=(40, 34, 30)); d.rectangle([W - 10, 0, W, H], fill=(40, 34, 30))
d.rectangle([W // 2 - 5, 0, W // 2 + 5, H], fill=(40, 34, 30)); d.rectangle([0, H // 3 - 4, W, H // 3 + 4], fill=(40, 34, 30))
im.save(os.path.join(OUT, 'window_glow.png'), optimize=True)

# ---------- shop signs atlas (4 rows) ----------
fp = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
font = ImageFont.truetype(fp, 64)
signs = [('HARBOR END BOOKS', (34, 58, 52), (236, 220, 180)), ('TIDELINE CAFE', (110, 40, 36), (248, 232, 200)),
         ('OLYMPIC HARDWARE', (30, 44, 70), (230, 220, 190)), ('NETSIDE REPAIR', (60, 66, 44), (240, 226, 170))]
sg = Image.new('RGB', (1024, 512)); d = ImageDraw.Draw(sg)
for i, (t, bg, fg) in enumerate(signs):
    y0 = i * 128; d.rectangle([0, y0, 1024, y0 + 128], fill=bg)
    d.rectangle([8, y0 + 8, 1016, y0 + 120], outline=fg, width=4)
    tw = d.textlength(t, font=font); d.text(((1024 - tw) / 2, y0 + 26), t, font=font, fill=fg)
sg.save(os.path.join(OUT, 'shop_signs.png'), optimize=True)

# ---------- mountain ridge profiles + painted textures ----------
def ridge(n, seed, amp, sharp, octs=6):
    r = np.random.default_rng(seed); x = np.linspace(0, 1, n); y = np.zeros(n); a = 1.0
    for o in range(octs):
        k = 3 * 2 ** o; ph = r.random(k + 2)
        v = np.interp(x * k, np.arange(k + 2), ph)
        if sharp: v = 1 - np.abs(v * 2 - 1)
        y += a * v; a *= 0.5
    y = (y - y.min()) / (y.max() - y.min()); return y * amp

N = 256
prof = {
  'olympics': (0.3 + 0.7 * (0.55 * ridge(N, 5, 1.0, True) + 0.45 * ridge(N, 9, 1.0, True)) ** 1.15).tolist(),
  'midridge': (0.35 + 0.65 * ridge(N, 6, 1.0, False, 5)).tolist(),
  'foothills': (0.45 + 0.55 * ridge(N, 7, 1.0, False, 5)).tolist(),
}
json.dump(prof, open(os.path.join(OUT, 'ridge_profiles.json'), 'w'))

def paint_layer(p, W, H, kind, seed):
    p = np.array(p); px = np.interp(np.linspace(0, 1, W), np.linspace(0, 1, len(p)), p)
    v = 1 - np.arange(H)[:, None] / (H - 1)          # 1 at top of texture == v=1 at max height
    hgt = v * np.ones((1, W))                        # normalised height for each texel
    n1 = fbm(H, W, 6, 4, seed); n2 = fbm(H, W, 4, 16, seed + 1)
    if kind == 'olympics':
        st = np.asarray(Image.fromarray((fbm(16, W, 4, 2, seed + 7) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.0
        gully = np.clip((st - 0.5) * 2.2 + 0.5 + (n2 - 0.5) * 0.6, 0, 1)
        snowline = 0.49 + 0.12 * (n1 - 0.5) + 0.25 * np.clip(gully - 0.6, 0, 1)
        snow = np.clip((hgt - snowline) * 9, 0, 1)
        rock = col('#46505F') * (0.6 + 0.5 * n2[..., None]) * (0.8 + 0.3 * gully[..., None])
        forest = col('#2B3A3A') * (0.75 + 0.3 * n2[..., None])
        fz = np.clip((0.42 + 0.1 * (n1 - 0.5) - hgt) * 10, 0, 1)[..., None]
        base = rock * (1 - fz) + forest * fz
        snowc = col('#EEF2F7') * (0.84 + 0.16 * n1[..., None]) - 0.10 * np.clip(gully[..., None] - 0.55, 0, 1)
        a = base * (1 - snow[..., None]) + snowc * snow[..., None]
    elif kind == 'midridge':
        a = col('#2E4448') * (0.75 + 0.4 * n2[..., None]) + 0.05
        snow = np.clip((hgt - 0.86) * 8, 0, 1) * (n1 > 0.5)
        a = a * (1 - snow[..., None]) + col('#C8D2DA') * snow[..., None]
    else:
        trees = (fbm(H, W, 3, 64, seed + 2) > 0.5)
        a = col('#1F3226') * (0.7 + 0.45 * n2[..., None]) * np.where(trees, 1.0, 0.82)[..., None]
        clear = np.clip((fbm(H, W, 3, 4, seed + 3) - 0.68) * 5, 0, 1)
        a = a * (1 - clear[..., None]) + col('#4D5A3A') * clear[..., None]
    return a

save(paint_layer(prof['olympics'], 2048, 512, 'olympics', 111), 'ridge_olympics.png')
save(paint_layer(prof['midridge'], 1024, 256, 'midridge', 121), 'ridge_mid.png')
save(paint_layer(prof['foothills'], 1024, 256, 'foothills', 131), 'ridge_foothills.png')

# ---------- soft low cloud / mist card ----------
W, H = 512, 256
n = fbm(H, W, 6, 2, 141)
yy = np.linspace(-1, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None, :]
env = np.clip(1 - (xx ** 2) ** 1.5 - (yy * 1.25) ** 2, 0, 1)
al = np.clip((n * env - 0.18) * 2.2, 0, 1) ** 1.3
rgb = np.ones((H, W, 3)) * (0.86 + 0.14 * (1 - (yy + 1) / 2))[..., None]
Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'mist_card.png'), optimize=True)
print('textures ok', sorted(os.listdir(OUT)))
