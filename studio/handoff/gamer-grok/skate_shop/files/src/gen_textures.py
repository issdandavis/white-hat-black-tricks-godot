"""Original painted textures for the Harbor End skate shop (Graphy 2, Dec 16 2026). PIL only."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "textures")
F = "/usr/share/fonts/truetype/sand-box/google/"
def font(p, s): return ImageFont.truetype(F + p, s)
BRUSH = "Caveat Brush/CaveatBrush-Regular.ttf"; HAND = "Architects Daughter/ArchitectsDaughter-Regular.ttf"
SLAB = "Alfa Slab One/AlfaSlabOne-Regular.ttf"; PEN = "Nanum Pen Script/NanumPenScript-Regular.ttf"
rng = random.Random(7)

def grain(im, amt=10, seed=1):
    n = Image.effect_noise(im.size, amt).convert("L")
    return ImageChops.overlay(im, Image.merge("RGB", (n, n, n)))

def wood_bg(w, h, base=(150, 110, 70), dark=(95, 62, 36), seed=3, planks=0):
    r = random.Random(seed); im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im)
    for i in range(int(w * h / 90)):
        x = r.randrange(w); y = r.randrange(h); L = r.randrange(20, 160)
        c = tuple(int(base[k] + (dark[k] - base[k]) * r.random()) for k in range(3))
        d.line([(x, y), (x + L * (1 if w >= h else 0.1), y + L * (0.1 if w >= h else 1))], fill=c, width=1)
    if planks:
        for k in range(1, planks): d.line([(0, h * k / planks), (w, h * k / planks)], fill=dark, width=3)
    return grain(im, 8)

def wobble_text(d, xy, text, fnt, fill, anchor="mm", stroke=0, stroke_fill=None):
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)

# ---------------- storefront sign ----------------
def sign():
    W, H = 1024, 256
    im = wood_bg(W, H, (168, 124, 78), (112, 76, 44), 5, planks=4); d = ImageDraw.Draw(im)
    # painted cream panel with teal border, hand-painted look
    d.rounded_rectangle([18, 16, W - 18, H - 16], 22, fill=(238, 230, 206), outline=(22, 92, 92), width=12)
    d.rounded_rectangle([40, 38, W - 40, H - 38], 12, outline=(196, 82, 48), width=4)
    wobble_text(d, (W / 2 + 3, 112 + 3), "SALTWATER DECKS", font(BRUSH, 118), (40, 60, 70))
    wobble_text(d, (W / 2, 112), "SALTWATER DECKS", font(BRUSH, 118), (20, 84, 92))
    wobble_text(d, (W / 2, 196), "SHAPED  ·  REPAIRED  ·  NAMED", font(SLAB, 30), (190, 78, 44))
    # little waves at the sides
    for sx in (78, W - 78):
        for k in range(2):
            pts = [(sx - 26 + t * 4, 120 + k * 14 + 5 * math.sin(t * 0.9)) for t in range(14)]
            d.line(pts, fill=(20, 84, 92), width=4)
    # paint wear
    r = random.Random(2)
    for i in range(60):
        x, y = r.randrange(W), r.randrange(H)
        if r.random() < 0.5: d.ellipse([x, y, x + r.randrange(2, 6), y + 2], fill=(168, 124, 78))
    im.save(os.path.join(OUT, "sign_saltwater_decks.png"))

def open_sign():
    W, H = 256, 160
    im = Image.new("RGB", (W, H), (34, 40, 44)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, W - 6, H - 6], 14, outline=(200, 205, 200), width=5)
    wobble_text(d, (W / 2, H / 2 + 4), "OPEN", font(BRUSH, 92), (255, 120, 90))
    wobble_text(d, (W / 2, H / 2 + 4), "OPEN", font(BRUSH, 92), (255, 150, 110))
    im.save(os.path.join(OUT, "sign_open_neon.png"))

def hours():
    W, H = 256, 320
    im = Image.new("RGB", (W, H), (240, 236, 222)); d = ImageDraw.Draw(im)
    d.rectangle([4, 4, W - 5, H - 5], outline=(22, 92, 92), width=5)
    wobble_text(d, (W / 2, 44), "HOURS", font(BRUSH, 52), (22, 92, 92))
    lines = ["Mon-Fri  10 - 7", "Sat  9 - 8", "Sun  11 - 5", "", "Tune-ups", "while you wait", "(bring snacks)"]
    for i, t in enumerate(lines): wobble_text(d, (W / 2, 100 + i * 30), t, font(HAND, 22), (50, 50, 55))
    im.save(os.path.join(OUT, "poster_hours.png"))

def goodbye():
    W, H = 256, 192
    im = Image.new("RGB", (W, H), (246, 238, 214)); d = ImageDraw.Draw(im)
    for y in range(40, H, 28): d.line([(12, y), (W - 12, y)], fill=(200, 210, 220), width=1)
    txt = ["Dear Biscuit,", "you carried 1,204", "kickflips & one very", "brave ollie off the", "ferry ramp. Rest well.", "- Freya"]
    for i, t in enumerate(txt): d.text((18, 8 + i * 28), t, font=font(PEN, 26), fill=(40, 50, 110))
    im.save(os.path.join(OUT, "note_goodbye.png"))

def price_board():
    W, H = 512, 384
    im = Image.new("RGB", (W, H), (36, 48, 46)); d = ImageDraw.Draw(im)
    d.rectangle([6, 6, W - 7, H - 7], outline=(150, 110, 70), width=10)
    wobble_text(d, (W / 2, 48), "FREYA'S PRICE BOARD", font(BRUSH, 52), (240, 230, 200))
    rows = [("Complete deck", "$45"), ("Grip tape swap", "$6"), ("Bearing clean", "$4"), ("New name + note", "free"), ("Trick lesson (1 hr)", "$12")]
    for i, (a, b) in enumerate(rows):
        y = 110 + i * 50
        d.text((40, y), a, font=font(HAND, 34), fill=(230, 230, 220)); d.text((W - 40, y), b, font=font(HAND, 34), fill=(250, 200, 90), anchor="ra")
    im.save(os.path.join(OUT, "price_board.png"))

# ---------------- deck graphics (atlas 4x2 of 256x640 cells) ----------------
CW, CH = 256, 640
def deck_mask():
    m = Image.new("L", (CW, CH), 0); d = ImageDraw.Draw(m)
    pts = []
    L = CH - 16; Wd = CW - 36
    for i in range(121):
        t = i / 120; y = 8 + t * L; x = (t - 0.5) * L
        half = Wd / 2
        e = abs(x) - (L / 2 - Wd / 2)
        if e > 0: half = Wd / 2 * math.sqrt(max(0, 1 - (e / (Wd / 2)) ** 2))
        pts.append((CW / 2 - half, y))
    for i in range(120, -1, -1):
        t = i / 120; y = 8 + t * L; x = (t - 0.5) * L
        half = Wd / 2
        e = abs(x) - (L / 2 - Wd / 2)
        if e > 0: half = Wd / 2 * math.sqrt(max(0, 1 - (e / (Wd / 2)) ** 2))
        pts.append((CW / 2 + half, y))
    d.polygon(pts, fill=255); return m

def gull(d, cx, cy, s, col, lw=6):
    d.arc([cx - s, cy - s * 0.5, cx, cy + s * 0.5], 200, 340, fill=col, width=lw)
    d.arc([cx, cy - s * 0.5, cx + s, cy + s * 0.5], 200, 340, fill=col, width=lw)

def wave(d, y0, amp, col, lw, phase=0, x0=0, x1=CW):
    pts = [(x, y0 + amp * math.sin(x * 0.035 + phase)) for x in range(x0, x1, 4)]
    d.line(pts, fill=col, width=lw)

def decks():
    atlas = Image.new("RGB", (CW * 4, CH * 2), (120, 90, 60)); mask = deck_mask()
    names = []
    for k in range(8):
        im = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(im)
        if k == 0:   # GULL PATROL
            for y in range(CH):
                t = y / CH; d.line([(0, y), (CW, y)], fill=(int(60 + 120 * t), int(150 + 60 * t), int(170 + 50 * t)))
            d.ellipse([CW / 2 - 70, 150, CW / 2 + 70, 290], fill=(250, 214, 120))
            for i, (gx, gy, s) in enumerate(((70, 120, 34), (150, 90, 26), (190, 150, 20))): gull(d, gx, gy, s, (250, 250, 245), 7)
            for j in range(5): wave(d, 360 + j * 48, 16, (20 + j * 6, 70 + j * 8, 110 + j * 6), 26, j)
            for j in range(5): wave(d, 350 + j * 48, 16, (240, 245, 240), 5, j)
            wobble_text(d, (CW / 2, 540), "GULL", font(SLAB, 50), (250, 245, 230)); wobble_text(d, (CW / 2, 590), "PATROL", font(SLAB, 44), (250, 245, 230))
        elif k == 1:  # BIG SWELL
            d.rectangle([0, 0, CW, CH], fill=(18, 40, 80))
            d.pieslice([-160, 120, 300, 620], 180, 360, fill=(30, 120, 150))
            d.pieslice([-120, 170, 260, 600], 180, 360, fill=(60, 170, 180))
            d.arc([-170, 100, 320, 640], 190, 330, fill=(245, 245, 235), width=22)
            for j in range(4): wave(d, 470 + j * 40, 10, (200, 230, 235), 6, j)
            wobble_text(d, (CW / 2, 70), "BIG SWELL", font(BRUSH, 60), (250, 240, 210))
        elif k == 2:  # HARBOR STATE
            d.rectangle([0, 0, CW, CH], fill=(34, 46, 84))
            d.polygon([(28, 90), (CW - 28, 90), (CW - 28, 470), (CW / 2, 560), (28, 470)], fill=(214, 150, 50))
            d.polygon([(42, 104), (CW - 42, 104), (CW - 42, 460), (CW / 2, 542), (42, 460)], fill=(34, 46, 84))
            wobble_text(d, (CW / 2, 170), "HARBOR", font(SLAB, 46), (240, 235, 220)); wobble_text(d, (CW / 2, 225), "STATE", font(SLAB, 52), (240, 235, 220))
            # anchor
            ax, ay = CW / 2, 360
            d.ellipse([ax - 14, ay - 90, ax + 14, ay - 62], outline=(214, 150, 50), width=7)
            d.line([(ax, ay - 62), (ax, ay + 50)], fill=(214, 150, 50), width=9)
            d.line([(ax - 40, ay - 40), (ax + 40, ay - 40)], fill=(214, 150, 50), width=8)
            d.arc([ax - 60, ay - 30, ax + 60, ay + 70], 10, 170, fill=(214, 150, 50), width=9)
            wobble_text(d, (CW / 2, 490), "COLLEGE", font(SLAB, 30), (214, 150, 50))
        elif k == 3:  # HACKER GLYPH (dive-world nod, PG)
            d.rectangle([0, 0, CW, CH], fill=(14, 20, 18))
            for y in range(0, CH, 16): d.line([(0, y), (CW, y)], fill=(20, 40, 30), width=1)
            g = (80, 240, 140)
            wobble_text(d, (CW / 2, 110), ">_", font("JetBrains Mono/JetBrainsMono-VariableFont_wght.ttf", 110), g)
            for i, t in enumerate(["01001000", "10110101", "01100001", "11010010", "00101101"]):
                d.text((CW / 2, 220 + i * 44), t, font=font("JetBrains Mono/JetBrainsMono-VariableFont_wght.ttf", 36), fill=(60, 190, 110), anchor="mm")
            d.rectangle([40, 470, CW - 40, 560], outline=g, width=4)
            wobble_text(d, (CW / 2, 515), "ROOT", font(SLAB, 50), g)
        elif k == 4:  # CEDAR GRAIN
            im = wood_bg(CW, CH, (176, 132, 86), (120, 82, 48), 11); d = ImageDraw.Draw(im)
            for j in range(6):
                x = 30 + j * 36; pts = [(x + 8 * math.sin(y * 0.02 + j), y) for y in range(0, CH, 6)]
                d.line(pts, fill=(110, 72, 40), width=3)
            d.ellipse([CW / 2 - 34, 300, CW / 2 + 34, 372], outline=(100, 64, 36), width=5)
            wobble_text(d, (CW / 2, 520), "old growth", font(BRUSH, 44), (70, 42, 22))
        elif k == 5:  # TIDEPOOL
            d.rectangle([0, 0, CW, CH], fill=(226, 206, 170))
            r = random.Random(5)
            for i in range(26):
                x, y, rr = r.randrange(CW), r.randrange(CH), r.randrange(12, 34)
                d.ellipse([x - rr, y - rr * 0.7, x + rr, y + rr * 0.7], fill=r.choice([(120, 160, 150), (170, 120, 100), (90, 130, 140)]))
            # starfish (5-point, cartoon)
            cx, cy, R = CW / 2, 300, 80; pts = []
            for i in range(10):
                a = -math.pi / 2 + i * math.pi / 5; rr = R if i % 2 == 0 else R * 0.42
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            d.polygon(pts, fill=(222, 110, 70), outline=(120, 50, 30))
            wobble_text(d, (CW / 2, 520), "TIDEPOOL", font(BRUSH, 58), (40, 80, 90))
        elif k == 6:  # FERRY WAKE stripes
            cols = [(230, 90, 60), (240, 200, 90), (40, 120, 120), (240, 235, 220)]
            for i in range(CH // 40 + 8):
                y = i * 40 - 80
                d.polygon([(0, y), (CW, y - 90), (CW, y - 50), (0, y + 40)], fill=cols[i % 4])
            d.rounded_rectangle([30, 270, CW - 30, 370], 16, fill=(30, 40, 60))
            wobble_text(d, (CW / 2, 320), "FERRY WAKE", font(SLAB, 34), (250, 240, 220))
        else:  # BISCUIT (retired memorial deck, doodled)
            d.rectangle([0, 0, CW, CH], fill=(200, 70, 60))
            d.ellipse([CW / 2 - 80, 200, CW / 2 + 80, 360], fill=(222, 176, 110), outline=(120, 80, 40), width=5)
            for i in range(7):
                a = i * 0.9; x = CW / 2 + 50 * math.cos(a); y = 280 + 50 * math.sin(a)
                d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(90, 56, 30))
            wobble_text(d, (CW / 2, 440), "BISCUIT", font(BRUSH, 64), (255, 240, 210))
            wobble_text(d, (CW / 2, 500), "R.I.P.  (retired)", font(HAND, 26), (255, 230, 200))
            for (hx, hy) in ((50, 90), (200, 120), (60, 560)):
                d.ellipse([hx - 12, hy - 8, hx, hy + 6], fill=(255, 200, 200)); d.ellipse([hx, hy - 8, hx + 12, hy + 6], fill=(255, 200, 200))
                d.polygon([(hx - 12, hy), (hx + 12, hy), (hx, hy + 18)], fill=(255, 200, 200))
        # bolt holes + wear
        for (bx, by) in ((CW / 2 - 26, 150), (CW / 2 + 26, 150), (CW / 2 - 26, 196), (CW / 2 + 26, 196),
                         (CW / 2 - 26, CH - 196), (CW / 2 + 26, CH - 196), (CW / 2 - 26, CH - 150), (CW / 2 + 26, CH - 150)):
            d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(30, 30, 30))
        im = grain(im, 7)
        im = Image.composite(im, Image.new("RGB", (CW, CH), (150, 112, 70)), mask)
        atlas.paste(im, ((k % 4) * CW, (k // 4) * CH))
    atlas.save(os.path.join(OUT, "deck_atlas.png"))

def grip():
    W = H = 256; im = Image.new("RGB", (W, H), (22, 22, 24)); im = grain(im, 40)
    d = ImageDraw.Draw(im); d.rectangle([W * 0.42, H * 0.42, W * 0.58, H * 0.58], outline=(70, 70, 72), width=2)
    im.save(os.path.join(OUT, "grip_tape.png"))

# ---------------- stickers ----------------
def stickers():
    S = 512; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pal = [(230, 80, 60), (40, 140, 140), (240, 190, 60), (90, 70, 150), (250, 245, 235), (40, 50, 80), (120, 180, 70), (240, 130, 170)]
    cells = [(c, r) for r in range(4) for c in range(4)]
    labels = ["OLLIE", "BAIL #42", "SK8", "TIDEPOOL", "GULL", "HSC", "PUSH!", "404", "WAH!", "KICKFLIP", "SHRED", "SALTY", "NO FEAR", "GG", "ROOT", "BISCUIT"]
    for i, (c, r) in enumerate(cells):
        x0, y0 = c * 128, r * 128; col = pal[i % len(pal)]; ink = (30, 30, 35) if sum(col) > 380 else (250, 250, 245)
        kind = i % 4
        if kind == 0:
            d.ellipse([x0 + 8, y0 + 8, x0 + 120, y0 + 120], fill=col + (255,), outline=(250, 250, 245, 255), width=5)
        elif kind == 1:
            d.rounded_rectangle([x0 + 6, y0 + 26, x0 + 122, y0 + 102], 14, fill=col + (255,), outline=(250, 250, 245, 255), width=5)
        elif kind == 2:
            pts = []
            for k in range(16):
                a = k * math.pi / 8; rr = 58 if k % 2 == 0 else 40
                pts.append((x0 + 64 + rr * math.cos(a), y0 + 64 + rr * math.sin(a)))
            d.polygon(pts, fill=col + (255,), outline=(250, 250, 245, 255))
        else:
            d.polygon([(x0 + 64, y0 + 6), (x0 + 122, y0 + 64), (x0 + 64, y0 + 122), (x0 + 6, y0 + 64)], fill=col + (255,), outline=(250, 250, 245, 255))
        t = labels[i]; fs = 30 if len(t) <= 5 else 22
        d.text((x0 + 64, y0 + 64), t, font=font(BRUSH, fs), fill=ink + (255,), anchor="mm")
    im.save(os.path.join(OUT, "sticker_atlas.png"))

def awning():
    W, H = 512, 256
    im = Image.new("RGB", (W, H), (230, 226, 210)); d = ImageDraw.Draw(im)
    for i in range(0, W, 64):
        if (i // 64) % 2 == 0: d.rectangle([i, 0, i + 64, H], fill=(24, 104, 102))
    im = grain(im, 6)
    # corrugation shading
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 8): d.line([(x, 0), (x, H)], fill=(0, 0, 0, 28), width=2)
    im.save(os.path.join(OUT, "awning_corrugated_teal.png"))

if __name__ == "__main__":
    sign(); open_sign(); hours(); goodbye(); price_board(); decks(); grip(); stickers(); awning()
    print("textures ok", sorted(os.listdir(OUT)))
