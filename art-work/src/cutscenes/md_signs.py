"""Moving-day test: sign / label textures drawn with Pillow (our own art; fonts are SIL OFL, baked in).
Run: python3 md_signs.py   -> /workspace/cs_moving_day_work/tex/*.png
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw
import artlib
from artlib import font
OUT = "/workspace/cs_moving_day_work/tex"
os.makedirs(OUT, exist_ok=True)

def sign(name, lines, w=1024, h=256, bg=(0, 0, 0, 0), fg=(255, 255, 255), fontname="bangers", size=None, border=None, glow=None, pad=14):
    im = Image.new("RGBA", (w, h), bg); d = ImageDraw.Draw(im)
    n = len(lines)
    sz = size or int((h - 2 * pad) / n * 0.92)
    # shrink to fit width
    while True:
        f = font(fontname, sz)
        ww = max(d.textlength(t, font=f) for t in lines)
        if ww <= w - 2 * pad - 10 or sz < 10: break
        sz -= 2
    lh = sz * 1.08
    y0 = (h - lh * n) / 2
    if border: d.rectangle([4, 4, w - 5, h - 5], outline=border, width=6)
    for i, t in enumerate(lines):
        tw = d.textlength(t, font=f)
        d.text(((w - tw) / 2, y0 + i * lh), t, font=f, fill=fg)
    im.save(os.path.join(OUT, name + ".png")); return im

CYAN, PINK, GOLD, LIME, CREAM = (60, 240, 255), (255, 70, 190), (255, 204, 64), (190, 255, 60), (255, 244, 220)
NAVY = (36, 30, 58)
sign("laundry", ["HARBOR COIN LAUNDRY"], 1536, 192, fg=CYAN)
sign("cafe", ["CAFE ROW COFFEE"], 1280, 240, fg=PINK)
sign("cafe_sub", ["open late · closers ride the last bus"], 1280, 96, fg=GOLD, fontname="ui")
sign("thrift", ["THRIFT"], 640, 200, fg=GOLD)
sign("bikefix", ["BIKE FIX"], 640, 180, fg=PINK)
sign("arcade", ["PIXEL ARCADE"], 1024, 200, fg=CYAN)
sign("noodle", ["NOODLE BAR"], 1024, 200, fg=PINK)
sign("copy", ["COPY + PRINT 24H"], 1280, 200, fg=LIME)
sign("busstop", ["CAFE ROW", "last bus 23:45"], 512, 320, bg=(30, 120, 240, 255), fg=(255, 255, 255), fontname="ui", pad=30)
sign("transit", ["HARBOR TRANSIT"], 1024, 128, fg=CYAN)
sign("busfront", ["HARBOR END · CAFE ROW"], 1024, 160, bg=(24, 22, 30, 255), fg=(255, 190, 60), fontname="bebas")
sign("bussign", ["LAST BUS · HARBOR END"], 1536, 128, bg=(0, 0, 0, 0), fg=LIME, fontname="bebas")
sign("door3a", ["3A  ↑"], 512, 160, fg=LIME)
sign("uni", ["HARBOR STATE UNIVERSITY", "est. this year (4-year degrees now!)"], 1536, 256, bg=(66, 52, 92, 255), fg=GOLD, fontname="cinzel")
sign("uni_sticker", ["(it's still the", "community college)"], 512, 200, bg=(255, 255, 150, 255), fg=(30, 30, 30), fontname="patrick", pad=14)
sign("free", ["FREE", "if you can get", "it upstairs"], 700, 500, bg=(250, 240, 200, 255), fg=(40, 35, 60), fontname="marker", border=(220, 40, 90), pad=26)
sign("couch_stamp", ["PROPERTY OF", "HARBOR COMMUNITY COLLEGE"], 900, 220, bg=(0, 0, 0, 0), fg=(255, 250, 215), fontname="typewriter", pad=10)
sign("quest", ["WANTED:", "brave hero to fix", "the milk frother"], 600, 420, bg=(244, 226, 180, 255), fg=(70, 40, 30), fontname="patrick", border=(150, 90, 50), pad=26)
sign("welcome", ["WELCOME BACK", "to the 3rd floor"], 900, 300, bg=(0, 0, 0, 0), fg=CREAM, fontname="patrick")
print("signs done")

# ---- couch fabric (ugly on purpose: green with mustard paisley swirls and a faded patch), facade grids for far buildings
import numpy as np, random
def couch_fabric(n=1024):
    rnd = random.Random(7)
    im = Image.new("RGB", (n, n), (82, 140, 52)); d = ImageDraw.Draw(im)
    for i in range(70):
        cx, cy = rnd.randint(0, n), rnd.randint(0, n); r = rnd.randint(34, 80)
        col = rnd.choice([(214, 170, 52), (52, 96, 44), (236, 196, 96), (120, 70, 40)])
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                x, y = cx + dx, cy + dy
                d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], outline=col, width=9)
                d.ellipse([x - r * 0.45, y - r * 0.27, x + r * 0.45, y + r * 0.27], fill=col)
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:n, 0:n]
    patch = np.exp(-(((xx - 640) / 200.0) ** 2 + ((yy - 380) / 150.0) ** 2))[..., None]
    a = a * (1 - 0.35 * patch) + np.array([176, 176, 120]) * 0.35 * patch     # a faded sun patch
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, "couch_fabric.png"))
couch_fabric()

def facade_grid(name, base, cols, rows, lit=0.35, seed=1, w=1024, h=1024):
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im)
    cw, rh = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * cw + cw * 0.22, r * rh + rh * 0.2; x1, y1 = (c + 1) * cw - cw * 0.22, (r + 1) * rh - rh * 0.22
            on = rnd.random() < lit
            col = (255, 176, 90) if on else (70, 98, 126)
            d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=(46, 40, 60)); d.rectangle([x0, y0, x1, y1], fill=col)
            d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y1], fill=(46, 40, 60), width=4)
    im.save(os.path.join(OUT, name + ".png"))
facade_grid("grid_brick", (176, 98, 80), 6, 5, 0.30, 1)
facade_grid("grid_cream", (232, 206, 160), 5, 5, 0.35, 2)
facade_grid("grid_blue", (120, 150, 190), 6, 5, 0.25, 3)
facade_grid("grid_pink", (226, 150, 160), 5, 5, 0.3, 4)
print("couch + grids done")

# round 2: the dead rider counter by the bus door (reads 000 with confidence), the last-bus timetable, the tip jar label
sign("counter0", ["RIDERS", "000"], 400, 300, bg=(18, 22, 20, 255), fg=(120, 255, 140), fontname="bebas", border=(70, 80, 75), pad=24)
sign("timetable", ["CAFE ROW · LOOP", "22:15   22:45   23:15", "LAST BUS 23:45"], 600, 420, bg=(245, 240, 225, 255), fg=(36, 30, 58), fontname="ui", border=(30, 120, 240), pad=30)
sign("basket_tag", ["MARA · NIGHT OFF"], 400, 90, bg=(255, 244, 220, 255), fg=(36, 30, 58), fontname="patrick", pad=10)

# round 3: the driver's clipboard tally (Gus stays off-panel; no readable names, just tally marks and a coffee ring)
def clipboard():
    import random; rnd = random.Random(7)
    im = Image.new("RGBA", (600, 800), (246, 242, 230, 255)); d = ImageDraw.Draw(im)
    for y in range(120, 780, 44): d.line([40, y, 560, y], fill=(170, 190, 220), width=2)
    d.line([110, 80, 110, 780], fill=(230, 150, 150), width=2)
    d.text((130, 70), "LOOP 7   ///", font=font("patrick", 34), fill=(60, 60, 90))
    for r in range(13):
        y = 128 + r * 44; n = rnd.choice([2, 3, 4, 5, 6, 7])
        d.line([50, y + 20, 95, y + 20], fill=(90, 90, 120), width=3)                       # scribble, not a name
        x = 140
        for k in range(n):
            if k % 5 == 4: d.line([x - 58, y + 30, x - 4, y + 6], fill=(40, 50, 110), width=4)
            else: d.line([x, y + 6 + rnd.randint(-2, 2), x + rnd.randint(-3, 3), y + 34], fill=(40, 50, 110), width=4); x += 16
    for k in range(3):                                                                           # coffee ring
        d.ellipse([330 + k, 430 + k, 520 - k, 620 - k], outline=(150, 100, 60, 150 - k * 40), width=6)
    im.save(os.path.join(OUT, "clipboard.png"))
clipboard()
