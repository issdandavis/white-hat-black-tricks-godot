"""Graphy 2 World Graphics Kit - Dec 10 academy / backroom / origin textures (all ours, PIL-generated).
Writes textures/academy/:
  news_panel.png      1024x576  TV news frame (Harbor News 7: Spirewater city alert + lower third); shader adds ticker, LIVE blink, scanlines
  news_ticker.png     2048x64   scrolling ticker strip (wraps horizontally)
  arcade_screen.png   512x512   'Dead Drop: Daybreak' attract screen (top-down spy floorplan); shader animates sweep + flicker
  arcade_marquee.png  1024x256  emissive marquee
  arcade_side.png     512x1024  cabinet side art (agent silhouette + gold/coral stripes)
  origin_trims.png    512x768   3 rows: 0 Flats Local, 1 Campus Scholar, 2 Arcade Runner (emblem plate + trim band)
  booth_leather.png / _nrm.png  oxblood tufted leather;  walnut_wood.png / _nrm.png  table + panelling
  felt_green.png      banker's lamp glass / table felt tint
Names are original. 'Dead Drop: Daybreak' is our own fictional arcade title (no IOI marks)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures", "academy")
os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FC = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
def F(p, s): return ImageFont.truetype(p if os.path.exists(p) else FB, s)
rng = random.Random(10)

def nrm_from(gray, strength=2.0):
    h = np.asarray(gray, dtype=np.float32) / 255.0
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8))

# ---------------- news panel
W, H = 1024, 576
im = Image.new("RGB", (W, H), (14, 22, 40)); d = ImageDraw.Draw(im)
for y in range(H):  # studio gradient
    t = y / H; d.line([(0, y), (W, y)], fill=(int(18 + 20 * t), int(30 + 14 * t), int(58 - 10 * t)))
# 'city at dusk' graphic: Spirewater skyline silhouette over water, with an alert ring
sky = Image.new("RGB", (640, 330), 0); sd = ImageDraw.Draw(sky)
for y in range(330):
    t = y / 330; sd.line([(0, y), (640, y)], fill=(int(40 + 150 * t), int(52 + 70 * t), int(96 - 20 * t)))
x = 0
while x < 640:
    w = rng.randint(18, 46); h = rng.randint(40, 190) if 200 < x < 460 else rng.randint(25, 110)
    sd.rectangle([x, 250 - h, x + w, 250], fill=(16, 20, 34))
    for wy in range(250 - h + 8, 246, 11):
        for wx in range(x + 4, x + w - 4, 8):
            if rng.random() < 0.35: sd.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 196, 110))
    x += w + rng.randint(0, 6)
sd.polygon([(318, 250), (322, 30), (326, 250)], fill=(16, 20, 34))  # the spire
sd.rectangle([0, 250, 640, 330], fill=(20, 34, 58))
for k in range(40):
    yy = rng.randint(254, 328); xx = rng.randint(0, 600); sd.line([(xx, yy), (xx + rng.randint(10, 40), yy)], fill=(255, 170, 90), width=1)
sd.ellipse([282, 70, 362, 150], outline=(255, 61, 107), width=5); sd.ellipse([300, 88, 344, 132], outline=(255, 61, 107), width=3)
im.paste(sky, (40, 40)); d.rectangle([40, 40, 680, 370], outline=(220, 228, 240), width=3)
d.text((700, 50), "HARBOR", font=F(FB, 46), fill=(240, 244, 250)); d.text((700, 100), "NEWS 7", font=F(FB, 46), fill=(255, 204, 64))
d.rectangle([700, 165, 984, 168], fill=(255, 204, 64))
for i, line in enumerate(["SPIREWATER", "CITY ALERT", "Transit grid", "back online", "after outage"]):
    d.text((700, 182 + i * 34, ), line, font=F(FB if i < 2 else FR, 28 if i < 2 else 24), fill=(240, 244, 250) if i < 2 else (190, 202, 220))
# lower third
d.rectangle([0, 392, W, 470], fill=(200, 26, 52)); d.rectangle([0, 470, W, 500], fill=(10, 14, 26))
d.text((24, 402), "CITY ALERT  ·  SPIREWATER PORT RESTORED", font=F(FC, 34), fill=(255, 255, 255))
d.text((24, 474), "LIVE FROM THE HARBOR END STUDIO  ·  CH 7", font=F(FR, 20), fill=(210, 216, 228))
d.rectangle([0, 500, W, H], fill=(8, 10, 18))   # ticker lane (shader draws news_ticker here, v 0.868..1)
d.rectangle([876, 22, 1000, 58], fill=(200, 26, 52)); d.text((894, 24), "LIVE", font=F(FB, 30), fill=(255, 255, 255))  # LIVE bug (shader blinks)
im.save(os.path.join(OUT, "news_panel.png"))
# ticker
T = Image.new("RGB", (2048, 64), (8, 10, 18)); td = ImageDraw.Draw(T)
items = ["HARBOR NEWS", "CITY ALERT: Spirewater port systems restored overnight", "CAMPUS: Harbor State finals week, library open 24h",
         "PIXEL ARCADE: Dead Drop high-score night Friday", "WEATHER: drizzle, 9°C, fog by the ferry", "LAST BUS 23:45 RUNS ON TIME"]
x = 16
for it in items:
    td.text((x, 12), it, font=F(FC, 34), fill=(255, 238, 200) if not it.startswith("CITY") else (255, 120, 140)); x += td.textlength(it, font=F(FC, 34)) + 18
    td.ellipse([x, 26, x + 12, 38], fill=(255, 204, 64)); x += 34
T = T.crop((0, 0, 2048, 64)); T.save(os.path.join(OUT, "news_ticker.png"))

# ---------------- arcade screen (attract mode: top-down floorplan, guard cones, dotted route)
A = Image.new("RGB", (512, 512), (6, 10, 14)); ad = ImageDraw.Draw(A)
for g in range(0, 512, 32): ad.line([(g, 0), (g, 512)], fill=(10, 32, 30)); ad.line([(0, g), (512, g)], fill=(10, 32, 30))
walls = [(40, 80, 470, 90), (40, 80, 50, 430), (460, 80, 470, 430), (40, 420, 470, 430), (200, 90, 210, 260), (300, 250, 470, 260), (40, 300, 160, 310)]
for wl in walls: ad.rectangle(wl, fill=(64, 230, 200))
for (cx, cy, a) in [(330, 160, 200), (120, 370, -30), (400, 360, 120)]:
    pts = [(cx, cy)] + [(cx + 90 * math.cos(math.radians(a + k)), cy + 90 * math.sin(math.radians(a + k))) for k in range(-25, 26, 5)]
    ad.polygon(pts, fill=(90, 20, 36)); ad.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 61, 107))
route = [(80, 400), (80, 330), (180, 330), (250, 300), (250, 200), (380, 210), (430, 120)]
for i in range(len(route) - 1):
    (x0, y0), (x1, y1) = route[i], route[i + 1]; n = int(math.hypot(x1 - x0, y1 - y0) / 12)
    for k in range(n): ad.ellipse([x0 + (x1 - x0) * k / n - 3, y0 + (y1 - y0) * k / n - 3, x0 + (x1 - x0) * k / n + 3, y0 + (y1 - y0) * k / n + 3], fill=(255, 204, 64))
ad.rectangle([420, 100, 446, 126], outline=(255, 204, 64), width=3)
ad.text((40, 24), "DEAD DROP", font=F(FB, 36), fill=(255, 204, 64)); ad.text((330, 34), "DAYBREAK", font=F(FB, 24), fill=(255, 61, 107))
ad.text((40, 452), "HI 0451270   INSERT COIN", font=F(FM, 26), fill=(64, 230, 200))
A.save(os.path.join(OUT, "arcade_screen.png"))
# marquee
M = Image.new("RGB", (1024, 256), (10, 8, 16)); md = ImageDraw.Draw(M)
for y in range(256):
    t = abs(y - 128) / 128; md.line([(0, y), (1024, y)], fill=(int(40 + 60 * (1 - t)), int(12 + 18 * (1 - t)), int(40 + 30 * (1 - t))))
for k in range(9):  # sunrise rays
    a = math.radians(200 + k * 17.5); md.polygon([(512, 250), (512 + 900 * math.cos(a), 250 + 900 * math.sin(a)), (512 + 900 * math.cos(a + 0.12), 250 + 900 * math.sin(a + 0.12))], fill=(70, 30, 50))
md.ellipse([412, 170, 612, 370], fill=(255, 170, 60)); md.rectangle([0, 238, 1024, 256], fill=(10, 8, 16))
md.text((512, 92), "DEAD DROP", font=F(FB, 104), fill=(255, 236, 190), anchor="mm", stroke_width=4, stroke_fill=(120, 30, 40))
md.text((512, 196), "D A Y B R E A K", font=F(FB, 40), fill=(255, 61, 107), anchor="mm")
md.rectangle([8, 8, 1015, 247], outline=(255, 204, 64), width=6)
M.save(os.path.join(OUT, "arcade_marquee.png"))
# side art
S = Image.new("RGB", (512, 1024), (18, 20, 26)); sd = ImageDraw.Draw(S)
for k, c in enumerate([(255, 204, 64), (255, 61, 107), (64, 230, 200)]):
    sd.polygon([(0, 700 + k * 60), (512, 380 + k * 60), (512, 410 + k * 60), (0, 730 + k * 60)], fill=c)
# agent silhouette (suit, coat tails, no weapon - PG): head, torso, legs
sd.ellipse([210, 200, 290, 290], fill=(6, 6, 8)); sd.polygon([(180, 300), (320, 300), (350, 560), (300, 560), (290, 760), (250, 760), (245, 600), (235, 760), (195, 760), (190, 560), (150, 560)], fill=(6, 6, 8))
sd.polygon([(320, 310), (420, 250), (430, 265), (330, 340)], fill=(6, 6, 8))  # arm raised holding a phone
sd.rectangle([418, 230, 440, 262], fill=(64, 230, 200))
sd.text((256, 900), "DEAD DROP", font=F(FB, 62), fill=(255, 236, 190), anchor="mm")
S.save(os.path.join(OUT, "arcade_side.png"))

# ---------------- origin trims atlas (512 x 768, 3 rows of 256): left 256 = emblem plate, right 256 = trim band
O = Image.new("RGB", (512, 768), 0); od = ImageDraw.Draw(O)
def plate(row, bg, fg, ink, draw_emblem, label):
    y0 = row * 256; od.rectangle([0, y0, 255, y0 + 255], fill=bg); od.ellipse([20, y0 + 20, 236, y0 + 236], fill=fg); od.ellipse([34, y0 + 34, 222, y0 + 222], fill=bg)
    draw_emblem(y0, ink); od.text((128, y0 + 212), label, font=F(FB, 17), fill=fg, anchor="mm")
    # trim band: base colour + two stripes + stitched edge
    od.rectangle([256, y0, 511, y0 + 255], fill=bg)
    od.rectangle([256, y0 + 80, 511, y0 + 104], fill=fg); od.rectangle([256, y0 + 150, 511, y0 + 162], fill=ink)
    for x in range(260, 512, 14): od.line([(x, y0 + 10), (x + 7, y0 + 10)], fill=fg, width=2); od.line([(x, y0 + 245), (x + 7, y0 + 245)], fill=fg, width=2)
def anchor_wave(y0, ink):  # Flats Local: tide wave + anchor
    od.line([(128, y0 + 60), (128, y0 + 160)], fill=ink, width=12); od.line([(98, y0 + 80), (158, y0 + 80)], fill=ink, width=10)
    od.arc([78, y0 + 100, 178, y0 + 175], 20, 160, fill=ink, width=12)
    for k in range(3): od.arc([60 + k * 46, y0 + 158, 110 + k * 46, y0 + 182], 180, 360, fill=ink, width=6)
def laurel_book(y0, ink):  # Campus Scholar: open book under a laurel
    od.polygon([(70, y0 + 120), (128, y0 + 135), (186, y0 + 120), (186, y0 + 165), (128, y0 + 180), (70, y0 + 165)], fill=ink)
    od.line([(128, y0 + 135), (128, y0 + 180)], fill=(0, 0, 0), width=3)
    for s in (-1, 1):
        for k in range(5):
            cx = 128 + s * (30 + k * 9); cy = y0 + 110 - k * 13 + k * k * 1.2
            od.ellipse([cx - 9, cy - 5, cx + 9, cy + 5], fill=ink)
def pixel_bolt(y0, ink):  # Arcade Runner: pixel lightning + joystick ball
    px = [(4, 0), (3, 1), (2, 2), (3, 2), (4, 2), (3, 3), (2, 4), (1, 5)]
    for (x, y) in px: od.rectangle([70 + x * 18, y0 + 50 + y * 18, 70 + x * 18 + 16, y0 + 50 + y * 18 + 16], fill=ink)
    od.line([(170, y0 + 170), (170, y0 + 120)], fill=ink, width=8); od.ellipse([155, y0 + 100, 185, y0 + 130], fill=(255, 61, 107))
plate(0, (34, 46, 66), (200, 100, 45), (226, 222, 210), anchor_wave, "FLATS")
plate(1, (96, 20, 30), (214, 172, 72), (240, 230, 205), laurel_book, "SCHOLAR")
plate(2, (14, 40, 44), (64, 230, 200), (255, 204, 64), pixel_bolt, "RUNNER")
O.save(os.path.join(OUT, "origin_trims.png"))

# ---------------- leather + walnut (+ normals)
def noise_img(w, h, scale, seed):
    r = np.random.default_rng(seed); n = np.zeros((h, w), np.float32)
    for o in range(4):
        s = max(1, int(scale / (2 ** o))); g = r.random((h // s + 2, w // s + 2)).astype(np.float32)
        n += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC), np.float32)[s:s + h, s:s + w] / 255 / (2 ** o)
    n -= n.min(); return n / n.max()
L = 512
yy, xx = np.mgrid[0:L, 0:L].astype(np.float32)
# tufted (chesterfield) leather: diamond cushions, creases between, a dark button at every crease crossing
p = 128.0
u = ((xx + yy) % p) / p - 0.5; v = ((xx - yy) % p) / p - 0.5
cush = 1 - np.clip(np.maximum(abs(u), abs(v)) * 2, 0, 1) ** 1.6
# button centres = diamond corners: where |u|~0.5 and |v|~0.5
d2 = (0.5 - abs(u)) ** 2 + (0.5 - abs(v)) ** 2
btn = np.exp(-d2 / 0.0012)
n = np.asarray(Image.fromarray((noise_img(L, L, 32, 3) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
hgt = np.clip(cush * 0.9 + n * 0.08 - btn * 0.6, 0, 1)
base = np.array([96, 24, 26], np.float32) / 255
col = base[None, None, :] * (0.5 + 0.6 * hgt[..., None]) * (0.94 + 0.12 * n[..., None]) * (1 - 0.55 * btn[..., None])
Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "booth_leather.png"))
nrm_from(Image.fromarray((hgt * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)), 3.0).save(os.path.join(OUT, "booth_leather_nrm.png"))
# walnut: long straight grain along U with a gentle low-frequency warp, fine fibres, a few darker growth bands
warp = noise_img(L, L, 128, 5)
rings = 0.5 + 0.5 * np.sin((yy + warp * 30.0) * 2 * np.pi / 12.8)
bands = 0.5 + 0.5 * np.sin((yy + warp * 80.0) * 2 * np.pi / 170.0)
fibres = np.asarray(Image.fromarray((np.random.default_rng(9).random((L, 24)) * 255).astype(np.uint8)).resize((L, L), Image.BICUBIC), np.float32) / 255
g = np.clip(0.55 * rings ** 3 + 0.3 * bands + 0.15 * fibres, 0, 1)
light = np.array([112, 70, 42], np.float32) / 255; dark = np.array([66, 39, 22], np.float32) / 255
wcol = light[None, None, :] * (1 - g[..., None]) + dark[None, None, :] * g[..., None]
Image.fromarray((np.clip(wcol, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "walnut_wood.png"))
nrm_from(Image.fromarray(((1 - g) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), 1.0).save(os.path.join(OUT, "walnut_wood_nrm.png"))
print("academy textures ->", sorted(os.listdir(OUT)))
