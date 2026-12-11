"""Shop-window interior cards (punch list #5): four painted "fake interiors", 1024x512, to hang 0.6-1 m behind each storefront pane.
Laundromat (washers, sleepy attendant), cafe (espresso bar, pastry case, pendant lamps), arcade (cabinets, a sci-fi rocket machine), noodle bar (steam, lanterns).
Original, drawn by code (Pillow + numpy, 2x supersampled). Lit-from-inside night look: warm light, dark corners, nothing photographic.
usage: python3 interiors.py -> ../city/interiors/interior_<name>_1024x512.png + INTERIORS_SHEET.png"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import artlib
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../city/interiors")); os.makedirs(OUT, exist_ok=True)
S = 2; W, H = 1024 * S, 512 * S
def C(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
def sc(p): return [(x * S, y * S) for x, y in p]
def amber_shift(a):
    """Punch list #21: window glow moves from #FFCC85 to #FFA45A (further from route gold #FFCC40). Warm, lit yellow-cream pixels
    (HSV hue 30-50 deg, bright) are rotated about 9 deg towards orange and made a touch more saturated; everything else is untouched."""
    x = np.clip(a[..., :3], 0, 255) / 255.0
    mx = x.max(-1); mn = x.min(-1); d = mx - mn + 1e-9
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60.0
    s_ = np.where(mx > 0, d / (mx + 1e-9), 0)
    w = np.clip((h - 24) / 8, 0, 1) * np.clip((52 - h) / 8, 0, 1) * np.clip((mx - 0.45) / 0.25, 0, 1) * np.clip((s_ - 0.15) / 0.2, 0, 1)
    h2 = h - 12.0 * w; s2 = np.clip(s_ * (1 + 0.10 * w), 0, 1)
    c = mx * s2; hp = (h2 % 360) / 60.0; xx = c * (1 - np.abs(hp % 2 - 1)); m = mx - c
    z = np.zeros_like(c)
    sel = [(c, xx, z), (xx, c, z), (z, c, xx), (z, xx, c), (xx, z, c), (c, z, xx)]
    i = np.floor(hp).astype(int) % 6
    out = np.stack([np.choose(i, [t[0] for t in sel]), np.choose(i, [t[1] for t in sel]), np.choose(i, [t[2] for t in sel])], -1) + m[..., None]
    res = a.copy(); res[..., :3] = out * 255.0
    return res

class Scene:
    def __init__(self, seed):
        self.img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); self.d = ImageDraw.Draw(self.img); self.rnd = random.Random(seed)
    def refresh(self): self.d = ImageDraw.Draw(self.img)
    def vgrad(self, box, top, bot, alpha=255):
        x0, y0, x1, y1 = [int(v * S) for v in box]
        w, h = max(1, x1 - x0), max(1, y1 - y0)
        t = np.linspace(0, 1, h)[:, None, None]; a = np.array(top[:3])[None, None, :]; b = np.array(bot[:3])[None, None, :]
        arr = (a * (1 - t) + b * t) * np.ones((1, w, 1))
        im = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
        if alpha < 255: im.putalpha(alpha)
        self.img.alpha_composite(im, (x0, y0)); self.refresh()
    def poly(self, pts, fill):
        self.d.polygon(sc(pts), fill=fill)
    def rect(self, box, fill, r=0, outline=None, w=1):
        x0, y0, x1, y1 = [v * S for v in box]
        if r: self.d.rounded_rectangle([x0, y0, x1, y1], int(r * S), fill=fill, outline=outline, width=max(1, int(w * S)))
        else: self.d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=max(1, int(w * S)))
    def ell(self, box, fill, outline=None, w=1):
        x0, y0, x1, y1 = [v * S for v in box]; self.d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline, width=max(1, int(w * S)))
    def line(self, pts, fill, w=2):
        self.d.line(sc(pts), fill=fill, width=int(w * S), joint="curve")
    def text(self, xy, s, font, size, fill, anchor="la", weight=None):
        self.d.text((xy[0] * S, xy[1] * S), s, font=artlib.font(font, size * S, weight), fill=fill, anchor=anchor)
    def glow(self, fn, radius, strength=1, mode="add"):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fn(ImageDraw.Draw(layer))
        bl = layer.filter(ImageFilter.GaussianBlur(radius * S))
        a = np.asarray(self.img).astype(np.float32); b = np.asarray(bl).astype(np.float32)
        if mode == "add": a[..., :3] = np.clip(a[..., :3] + b[..., :3] * (b[..., 3:4] / 255.0) * strength, 0, 255)
        else: a[..., :3] = a[..., :3] * (1 - b[..., 3:4] / 255 * strength) + b[..., :3] * (b[..., 3:4] / 255 * strength)
        self.img = Image.fromarray(a.astype(np.uint8), "RGBA"); self.refresh()
    def shadow(self, fn, radius=10, alpha=140):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fn(ImageDraw.Draw(layer))
        bl = layer.filter(ImageFilter.GaussianBlur(radius * S)); bl.putalpha(bl.getchannel("A").point(lambda v: int(v * alpha / 255)))
        self.img.alpha_composite(bl); self.refresh()
    def room(self, vp, back, wall, floor, ceil, side=None):
        """one-point perspective box: back = (x0, y0, x1, y1) of the rear wall, vp = vanishing point"""
        x0, y0, x1, y1 = back
        self.poly([(0, 0), (1024, 0), (x1, y0), (x0, y0)], ceil)
        self.poly([(0, 512), (1024, 512), (x1, y1), (x0, y1)], floor)
        self.poly([(0, 0), (x0, y0), (x0, y1), (0, 512)], side or wall)
        self.poly([(1024, 0), (x1, y0), (x1, y1), (1024, 512)], side or wall)
        self.rect((x0, y0, x1, y1), wall)
    def finish(self, name, vignette=0.55, grain=6, warm=None):
        im = self.img.convert("RGB").resize((1024, 512), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32)
        yy, xx = np.mgrid[0:512, 0:1024]; r = np.sqrt(((xx - 512) / 560) ** 2 + ((yy - 250) / 330) ** 2)
        a *= (1 - vignette * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None]
        rng = np.random.default_rng(5); a += rng.normal(0, grain, a.shape[:2])[..., None]
        if warm is not None: a *= np.array(warm)[None, None, :]
        a = amber_shift(a)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5))
        im.save(os.path.join(OUT, f"interior_{name}_1024x512.png")); return im

def person(s, x, y, scale, skin, shirt, hair, pose="sit", head_tilt=0):
    """simple painted figure at (x, y) = hip centre of a seated person; faces the window (the viewer)"""
    k = scale
    s.ell((x - 24 * k, y - 62 * k, x + 24 * k, y + 8 * k), shirt)                 # torso
    s.rect((x - 26 * k, y - 8 * k, x + 26 * k, y + 14 * k), shirt, 7 * k)
    s.ell((x - 17 * k, y - 100 * k + head_tilt, x + 17 * k, y - 62 * k + head_tilt), skin)  # head
    s.ell((x - 19 * k, y - 104 * k + head_tilt, x + 19 * k, y - 80 * k + head_tilt), hair)
    for sx in (-1, 1):                                                                    # closed, sleepy eyes
        s.line([(x + sx * 8 * k - 4 * k, y - 76 * k + head_tilt), (x + sx * 8 * k + 4 * k, y - 75 * k + head_tilt)], C("#2A1C16"), 1.6 * k)

# ------------------------------------------------------------------ 1. laundromat
def laundromat():
    s = Scene(1)
    s.room((512, 215), (150, 120, 874, 390), C("#8FB6B5"), C("#B8C2B8"), C("#DCE8E4"), side=C("#7DA3A3"))
    s.vgrad((150, 120, 874, 390), C("#A9CCCB"), C("#86AEAD"))
    # checker floor in perspective
    for i in range(-14, 15):
        for j in range(0, 9):
            def P(u, v):
                yv = 390 + (512 - 390) * v / 9; spread = (v / 9) ** 1.0
                xv = 512 + (u * 52) * (1 + spread * 2.4) * (1 if True else 1); return (xv, yv)
            if (i + j) % 2 == 0:
                a, b, c_, d_ = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)
                s.poly([a, b, c_, d_], C("#CFD6CC"))
    s.vgrad((0, 390, 1024, 512), (255, 255, 255), (30, 40, 40), alpha=70)
    # fluorescent ceiling strips
    for k, (xa, xb, ya, yb) in enumerate(((330, 700, 40, 54), (390, 640, 80, 90), (430, 600, 105, 111))):
        s.poly([(xa, ya), (xb, ya), (xb - 12, yb), (xa + 12, yb)], C("#F7FFF4"))
    s.glow(lambda d: [d.polygon(sc([(300, 36), (730, 36), (690, 62), (340, 62)]), fill=(240, 255, 245, 230)), d.polygon(sc([(380, 76), (650, 76), (630, 94), (400, 94)]), fill=(240, 255, 245, 200))], 16, 0.8)
    # back wall: row of washers
    for i in range(7):
        x = 170 + i * 100; y = 188
        s.shadow(lambda d, x=x, y=y: d.rounded_rectangle([(x + 6) * S, (y + 8) * S, (x + 90) * S, (y + 200) * S], 8 * S, fill=(0, 0, 0, 200)), 6, 120)
        s.rect((x, y, x + 88, y + 196), C("#EEF1EE"), 7, outline=C("#B9C3BF"), w=1.5)
        s.rect((x + 8, y + 8, x + 80, y + 28), C("#C9D3D0"), 3)                                   # control strip
        s.ell((x + 14, y + 11, x + 22, y + 19), C("#E85B4F") if i % 3 == 0 else C("#3E8E7E"))
        s.ell((x + 30, y + 10, x + 38, y + 18), C("#F3C04F"))
        cx, cy = x + 44, y + 108
        s.ell((cx - 36, cy - 36, cx + 36, cy + 36), C("#D5DCD9"), outline=C("#A3AFAB"), w=2)       # door ring
        s.ell((cx - 29, cy - 29, cx + 29, cy + 29), C("#27496B"))                                    # glass
        if i in (1, 2, 4, 5):                                                                         # clothes tumbling
            cols = [("#E5776A", "#F2C45A"), ("#6BA7C9", "#F4F1E6"), ("#9C7BB5", "#E5776A"), ("#7DB58C", "#F2C45A")][[1, 2, 4, 5].index(i)]
            s.ell((cx - 22, cy - 6, cx + 6, cy + 22), C(cols[0])); s.ell((cx - 4, cy - 22, cx + 24, cy + 4), C(cols[1])); s.ell((cx - 12, cy + 4, cx + 14, cy + 24), C(cols[0], 220))
        else:
            s.ell((cx - 22, cy + 6, cx + 22, cy + 28), C("#3E6F9A", 210))
        s.glow(lambda d, cx=cx, cy=cy: d.arc([(cx - 22) * S, (cy - 22) * S, (cx + 18) * S, (cy + 18) * S], 200, 300, fill=(255, 255, 255, 200), width=3 * S), 2, 0.9)
        s.rect((x + 18, y + 160, x + 70, y + 184), C("#DDE3E0"), 4)
        s.rect((x + 26, y + 168, x + 62, y + 176), C("#A9B5B1"), 2)
    # a basket and a folding table in front
    s.shadow(lambda d: d.ellipse([60 * S, 462 * S, 330 * S, 505 * S], fill=(0, 0, 0, 255)), 12, 150)
    s.rect((70, 396, 320, 420), C("#C9A66B"), 5)                                                       # table top
    s.rect((84, 420, 98, 486), C("#8E8F92")); s.rect((292, 420, 306, 486), C("#8E8F92"))
    for k in range(5):                                                                                # folded towels
        col = ["#E5776A", "#F4F1E6", "#6BA7C9", "#F2C45A", "#7DB58C"][k]
        s.rect((100 + k * 40, 382 - (k % 2) * 6, 134 + k * 40, 398), C(col), 4)
    s.rect((560, 420, 700, 494), C("#E85B4F"), 14, outline=C("#B8443B"), w=2)                          # laundry basket
    for k in range(4): s.line([(574 + k * 34, 428), (574 + k * 34, 488)], C("#B8443B"), 2)
    s.ell((572, 396, 690, 436), C("#F4F1E6")); s.ell((596, 388, 674, 424), C("#6BA7C9")); s.ell((620, 384, 668, 410), C("#F2C45A"))
    # attendant behind a counter, right side, chin on hand, half asleep
    s.shadow(lambda d: d.rectangle([740 * S, 400 * S, 1010 * S, 470 * S], fill=(0, 0, 0, 255)), 10, 110)
    s.rect((748, 398, 1010, 512), C("#5C7A8C"))
    s.rect((740, 388, 1018, 404), C("#D7C7A0"), 3)
    person(s, 868, 396, 1.35, C("#B88563"), C("#D98652"), C("#2B2220"), head_tilt=8)
    s.rect((828, 376, 912, 392), C("#EDE6D0"), 2); s.line([(838, 384), (902, 384)], C("#9B8F72"), 1.5)  # a magazine
    s.line([(838, 350), (838, 380)], C("#D98652"), 12); s.ell((828, 338, 850, 356), C("#B88563"))   # forearm and the hand under the chin
    # light spill and the dark of the corners
    s.glow(lambda d: d.rectangle([150 * S, 120 * S, 874 * S, 390 * S], fill=(255, 250, 235, 70)), 40, 0.35)
    return s.finish("laundromat", 0.5, 5)

# ------------------------------------------------------------------ 2. cafe
def cafe():
    s = Scene(2)
    s.room((512, 230), (170, 110, 854, 380), C("#6A3F2C"), C("#4B3426"), C("#2C1C17"), side=C("#5A3626"))
    s.vgrad((170, 110, 854, 380), C("#7A4A32"), C("#5A3524"))
    for r in range(0, 8):                                                                             # brick courses
        for k in range(0, 30):
            xo = 170 + k * 25.5 + (12 if r % 2 else 0); yo = 112 + r * 17
            if xo < 846: s.rect((xo, yo, xo + 23, yo + 15), C("#7E4D36" if (k + r) % 3 else "#6F4330"), 1)
    s.poly([(0, 512), (1024, 512), (854, 380), (170, 380)], C("#3C281E"))
    for k in range(-10, 12):                                                                          # floor boards in perspective
        s.line([(512 + k * 28, 380), (512 + k * 90, 512)], C("#2B1B14"), 1.5)
    # menu board with chalk lines
    s.rect((600, 132, 800, 232), C("#25302C"), 4, outline=C("#B58B52"), w=4)
    s.text((700, 142), "TODAY", "cinzel", 16, C("#EDE6D3"), "ma"); 
    for k, (a, b) in enumerate(((620, 760), (620, 735), (620, 770), (620, 700), (620, 750))):
        s.line([(a, 176 + k * 11), (b, 176 + k * 11)], C("#CFC8B4", 190), 2); s.line([(776, 176 + k * 11), (786, 176 + k * 11)], C("#CFC8B4", 190), 2)
    # shelves with cups and jars
    for yy in (130, 190):
        s.rect((190, yy + 30, 420, yy + 36), C("#C9A074"), 2)
        for k in range(9):
            col = ["#EDE6D3", "#C65B4B", "#D9A441", "#5E8E86", "#EDE6D3"][k % 5]
            s.rect((200 + k * 24, yy + 8, 216 + k * 24, yy + 30), C(col), 3)
    # pendant lamps
    for x in (260, 420, 520, 700):
        s.line([(x, 0), (x, 70 + (x % 40))], C("#1D1410"), 2)
    for x in (260, 420, 520, 700):
        ly = 70 + (x % 40)
        s.poly([(x - 26, ly + 28), (x + 26, ly + 28), (x + 12, ly), (x - 12, ly)], C("#D9A441"))
        s.glow(lambda d, x=x, ly=ly: d.ellipse([(x - 70) * S, (ly + 6) * S, (x + 70) * S, (ly + 130) * S], fill=(255, 190, 90, 150)), 26, 0.9)
        s.glow(lambda d, x=x, ly=ly: d.ellipse([(x - 20) * S, (ly + 22) * S, (x + 20) * S, (ly + 40) * S], fill=(255, 235, 170, 255)), 6, 1.0)
    # counter, espresso machine, pastry case
    s.shadow(lambda d: d.rectangle([60 * S, 372 * S, 900 * S, 480 * S], fill=(0, 0, 0, 255)), 14, 150)
    s.rect((50, 330, 910, 346), C("#C9A074"), 3)
    s.vgrad((50, 346, 910, 470), C("#7B4B33"), C("#4A2E21"))
    for k in range(14): s.line([(70 + k * 60, 352), (70 + k * 60, 464)], C("#3E271C", 160), 2)
    # espresso machine (brushed steel + copper), "HEPHAESTUS" plate
    s.rect((210, 252, 440, 330), C("#B7BCC0"), 6); s.rect((210, 252, 440, 270), C("#8F959B"), 6)
    s.rect((220, 276, 430, 306), C("#C28A4B"), 4)
    s.text((325, 282), "HEPHAESTUS", "cinzel", 13, C("#4A2E21"), "ma", 700)
    for x in (250, 325, 400):
        s.rect((x - 12, 306, x + 12, 318), C("#3B3B3D"), 2); s.rect((x - 3, 318, x + 3, 330), C("#3B3B3D"))
        s.rect((x - 9, 330, x + 9, 340), C("#EDE6D3"), 2)
    s.ell((300, 232, 350, 262), C("#C28A4B")); s.ell((312, 218, 338, 236), C("#B7BCC0"))
    s.glow(lambda d: [d.ellipse([(x - 6) * S, 196 * S, (x + 6) * S, 340 * S], fill=(255, 255, 255, 60)) for x in (250, 325, 400)], 12, 0.8)   # steam
    # pastry case on the right
    s.rect((540, 262, 800, 332), C("#9FC7C3", 70), 4, outline=C("#E8E1CC"), w=3)
    s.rect((546, 300, 794, 306), C("#EDE6D3"), 1)
    for k in range(7):
        x = 560 + k * 33
        s.ell((x, 280, x + 28, 300), C("#C98A45")); s.ell((x + 4, 282, x + 24, 296), C("#E1A95C"))
    for k in range(5):
        x = 566 + k * 46
        s.ell((x, 312, x + 38, 330), C("#EDE6D3")); s.ell((x + 5, 304, x + 33, 322), C("#D9738B" if k % 2 else "#E1B26B"))
    s.glow(lambda d: d.rectangle([540 * S, 262 * S, 800 * S, 332 * S], fill=(255, 215, 150, 120)), 14, 0.9)
    # stools in front of the counter (empty: it is late)
    for x in (130, 250, 370, 610, 730, 850):
        s.rect((x - 24, 436, x + 24, 450), C("#C65B4B"), 6); s.rect((x - 4, 450, x + 4, 500), C("#2B2B2D")); s.rect((x - 22, 498, x + 22, 506), C("#2B2B2D"), 3)
    # a plant by the window, a lit sign in the back
    s.ell((850, 150, 880, 190), C("#4E8A5B")); s.ell((832, 170, 868, 220), C("#3F7550")); s.rect((845, 215, 877, 245), C("#C65B4B"), 3)
    s.glow(lambda d: d.rectangle([170 * S, 110 * S, 854 * S, 380 * S], fill=(255, 190, 110, 60)), 50, 0.35)
    return s.finish("cafe", 0.55, 5, warm=(1.04, 1.0, 0.94))

# ------------------------------------------------------------------ 3. arcade
def arcade():
    s = Scene(3)
    s.room((512, 215), (210, 150, 814, 360), C("#161230"), C("#1B1636"), C("#0D0A1E"), side=C("#120E28"))
    for k in range(60):
        x = s.rnd.randint(0, 1024); y = s.rnd.randint(375, 510); r = 1.5 + (y - 375) / 60
        s.ell((x, y, x + r, y + r), C(["#E85B8F", "#3AC1D6", "#F2C45A"][k % 3], 150))
    # neon strips along the ceiling edges
    s.glow(lambda d: [d.line(sc([(0, 24), (210, 150)]), fill=(255, 70, 140, 255), width=5 * S), d.line(sc([(1024, 24), (814, 150)]), fill=(60, 200, 230, 255), width=5 * S),
                      d.line(sc([(210, 150), (814, 150)]), fill=(150, 90, 255, 255), width=4 * S)], 10, 1.2)
    def cabinet(x, y, w, h, col, screen, art, depth=0.0):
        s.shadow(lambda d: d.rectangle([(x + 4) * S, (y + h - 6) * S, (x + w + 10) * S, (y + h + 12) * S], fill=(0, 0, 0, 255)), 8, 160)
        s.poly([(x, y + 10), (x + w, y + 10), (x + w + 6, y + h), (x - 6, y + h)], C(col))
        s.rect((x + 3, y, x + w - 3, y + 24), C(col), 4)
        s.rect((x + 8, y + 2, x + w - 8, y + 20), C("#FFFFFF", 40), 3)                                # marquee
        sx0, sy0, sx1, sy1 = x + 10, y + 34, x + w - 10, y + 34 + (w - 20) * 0.8
        s.rect((sx0, sy0, sx1, sy1), C("#05060E"), 3)
        art(sx0, sy0, sx1, sy1)
        s.glow(lambda d: d.rectangle([sx0 * S, sy0 * S, sx1 * S, sy1 * S], fill=C(screen, 230)), 14, 0.7)
        s.rect((x + 6, sy1 + 6, x + w - 6, sy1 + 22), C("#0B0B16"), 3)
        for k in range(2): s.ell((x + w * (0.3 + 0.35 * k) - 5, sy1 + 9, x + w * (0.3 + 0.35 * k) + 5, sy1 + 19), C("#E85B4F" if k else "#3AC1D6"))
        s.ell((x + w * 0.18 - 4, sy1 + 10, x + w * 0.18 + 4, sy1 + 18), C("#F2C45A"))
    def a_inv(a, b, c_, d_):
        for r in range(3):
            for k in range(5): s.rect((a + 6 + k * 14, b + 8 + r * 12, a + 14 + k * 14, b + 14 + r * 12), C("#7CFF9A"), 1)
        s.rect((c_ - 38, d_ - 12, c_ - 22, d_ - 5), C("#7CFF9A"), 1)
    def a_race(a, b, c_, d_):
        s.poly([(a + 4, d_), ((a + c_) / 2 - 4, b + 8), ((a + c_) / 2 + 4, b + 8), (c_ - 4, d_)], C("#8A8A95")); s.rect(((a + c_) / 2 - 6, d_ - 20, (a + c_) / 2 + 6, d_ - 10), C("#F2C45A"), 2)
    def a_rocket(a, b, c_, d_):
        mx = (a + c_) / 2; s.ell((mx - 8, b + 8, mx + 8, d_ - 14), C("#EDE6D3")); s.poly([(mx - 8, b + 20), (mx, b + 4), (mx + 8, b + 20)], C("#E85B4F"))
        s.poly([(mx - 8, d_ - 24), (mx - 18, d_ - 8), (mx - 8, d_ - 14)], C("#E85B4F")); s.poly([(mx + 8, d_ - 24), (mx + 18, d_ - 8), (mx + 8, d_ - 14)], C("#E85B4F"))
        s.glow(lambda d: d.ellipse([(mx - 5) * S, (d_ - 16) * S, (mx + 5) * S, (d_ + 2) * S], fill=(255, 190, 70, 255)), 3, 1.2)
        for k in range(18):
            px, py = a + 4 + s.rnd.random() * (c_ - a - 8), b + 4 + s.rnd.random() * (d_ - b - 8); s.rect((px, py, px + 1.5, py + 1.5), C("#FFFFFF"))
    # left wall cabinets (receding), centre rocket machine, right wall cabinets
    cabinet(24, 170, 118, 270, "#C0374E", "#6C9BFF", a_inv)
    cabinet(150, 190, 96, 205, "#2F7FB0", "#FFB347", a_race)
    cabinet(782, 190, 96, 205, "#6C4BB5", "#6CFFC1", a_inv)
    cabinet(886, 170, 118, 270, "#2F9E8F", "#FF6C9B", a_race)
    cabinet(370, 168, 150, 300, "#E8A33B", "#FF7A4F", a_rocket)               # the sci-fi "rocket" machine
    s.text((445, 178), "ROCKET", "bangers", 22, C("#2A1A0E"), "ma")
    cabinet(528, 190, 96, 205, "#3A3F8F", "#6C9BFF", a_inv)
    # claw machine and a ticket counter
    s.rect((660, 230, 770, 400), C("#9FD4E8", 55), 4, outline=C("#E8E1CC"), w=3)
    for k in range(7): s.ell((668 + (k * 31) % 90, 360 + (k * 17) % 28, 692 + (k * 31) % 90, 392 + (k * 17) % 28), C(["#E85B8F", "#F2C45A", "#6BA7C9", "#7DB58C"][k % 4]))
    s.line([(715, 232), (715, 300)], C("#C0C0C8"), 3); s.poly([(703, 300), (727, 300), (721, 316), (709, 316)], C("#C0C0C8"))
    s.glow(lambda d: d.rectangle([660 * S, 230 * S, 770 * S, 400 * S], fill=(120, 200, 255, 90)), 18, 0.8)
    # neon sign, back wall
    s.glow(lambda d: d.rounded_rectangle([420 * S, 92 * S, 600 * S, 128 * S], 10 * S, outline=(255, 90, 160, 255), width=4 * S), 8, 1.3)
    s.text((510, 99), "PLAYER ONE", "bangers", 26, C("#FFE9F3"), "ma")
    s.glow(lambda d: d.text((510 * S, 99 * S), "PLAYER ONE", font=artlib.font("bangers", 26 * S), fill=(255, 90, 160, 255), anchor="ma"), 6, 1.2)
    # floor reflection of the screens
    s.vgrad((0, 372, 1024, 512), (255, 255, 255), (0, 0, 0), alpha=10)
    return s.finish("arcade", 0.45, 5)

# ------------------------------------------------------------------ 4. noodle bar
def noodle():
    s = Scene(4)
    s.room((512, 225), (190, 120, 834, 372), C("#5A241E"), C("#3A2420"), C("#241311"), side=C("#4A1F1A"))
    s.vgrad((190, 120, 834, 372), C("#6A2B22"), C("#4B1D18"))
    s.poly([(0, 512), (1024, 512), (834, 372), (190, 372)], C("#32201C"))
    for k in range(-9, 11): s.line([(512 + k * 30, 372), (512 + k * 100, 512)], C("#22130F"), 1.5)
    # paper lanterns
    lant = [(150, 70, 38), (300, 110, 30), (480, 60, 34), (660, 100, 30), (850, 66, 38), (400, 140, 24), (740, 150, 24)]
    for x, y, r in lant: s.line([(x, 0), (x, y - r)], C("#1B100D"), 2)
    for x, y, r in lant:
        s.glow(lambda d, x=x, y=y, r=r: d.ellipse([(x - r * 2.4) * S, (y - r * 2) * S, (x + r * 2.4) * S, (y + r * 2) * S], fill=(255, 130, 60, 110)), 22, 0.9)
        s.ell((x - r, y - r * 1.15, x + r, y + r * 1.15), C("#E65B3B"), outline=C("#9C2F20"), w=2)
        for k in (-0.55, 0, 0.55): s.line([(x + k * r, y - r * 1.1), (x + k * r * 0.9, y + r * 1.1)], C("#B73A24"), 1.3)
        s.rect((x - r * 0.45, y - r * 1.25, x + r * 0.45, y - r * 1.05), C("#2A1A14"), 2); s.rect((x - r * 0.45, y + r * 1.05, x + r * 0.45, y + r * 1.25), C("#2A1A14"), 2)
        s.glow(lambda d, x=x, y=y, r=r: d.ellipse([(x - r * 0.6) * S, (y - r * 0.8) * S, (x + r * 0.6) * S, (y + r * 0.8) * S], fill=(255, 220, 130, 255)), 6, 0.8)
    # menu boards (abstract marks only), open kitchen pass
    for x0 in (230, 330):
        s.rect((x0, 150, x0 + 88, 262), C("#171211"), 3, outline=C("#B58B52"), w=3)
        for k in range(6): s.line([(x0 + 12, 168 + k * 15), (x0 + 12 + 30 + (k * 23) % 36, 168 + k * 15)], C("#EDE6D3", 200), 3); s.line([(x0 + 70, 168 + k * 15), (x0 + 78, 168 + k * 15)], C("#F2C45A", 220), 3)
    s.rect((470, 168, 800, 300), C("#1B0F0C"), 4, outline=C("#7A4B2D"), w=4)                          # kitchen opening
    s.glow(lambda d: d.rectangle([476 * S, 174 * S, 794 * S, 294 * S], fill=(255, 150, 70, 120)), 16, 0.9)
    for x in (520, 640, 750):                                                                          # big pots with steam
        s.rect((x - 36, 250, x + 36, 296), C("#8F959B"), 6); s.rect((x - 40, 244, x + 40, 254), C("#B7BCC0"), 4)
        s.glow(lambda d, x=x: [d.ellipse([(x - 30 + k * 14) * S, (120 - k * 12) * S, (x + 8 + k * 14) * S, (250 - k * 6) * S], fill=(255, 235, 215, 70)) for k in range(3)], 16, 1.0)
    s.rect((470, 296, 800, 304), C("#C9A074"), 2)
    # counter, bowls with noodles and steam, stools
    s.shadow(lambda d: d.rectangle([40 * S, 372 * S, 940 * S, 484 * S], fill=(0, 0, 0, 255)), 14, 150)
    s.rect((30, 340, 950, 360), C("#8A5A36"), 4)
    s.vgrad((30, 360, 950, 470), C("#5E3A27"), C("#3A241A"))
    s.rect((30, 340, 950, 346), C("#B7835A"), 3)
    for i, x in enumerate((130, 270, 640, 820)):
        s.ell((x - 46, 322, x + 46, 346), C("#EDE6D3")); s.ell((x - 40, 322, x + 40, 338), C("#D9953E"))
        s.line([(x - 28, 330), (x + 24, 328)], C("#F2D9A0"), 3); s.line([(x - 20, 333), (x + 30, 331)], C("#F2D9A0"), 3)
        s.ell((x + 10, 326, x + 24, 332), C("#7DB58C")); s.ell((x - 24, 325, x - 12, 331), C("#E65B3B"))
        s.glow(lambda d, x=x: [d.ellipse([(x - 20 + k * 8) * S, (250 - k * 5) * S, (x + 14 + k * 8) * S, (326 - k * 4) * S], fill=(255, 245, 230, 65)) for k in range(2)], 12, 1.0)
        s.rect((x + 56, 318, x + 62, 344), C("#B58B52"), 1)                                           # chopsticks
    for x in (90, 200, 330, 570, 710, 880):
        s.ell((x - 24, 428, x + 24, 446), C("#2F5E8A")); s.rect((x - 4, 440, x + 4, 500), C("#222222")); s.ell((x - 20, 496, x + 20, 506), C("#222222"))
    s.text((330, 24), "NOODLES", "bangers", 40, C("#FFE9C9"), "ma")
    s.glow(lambda d: d.text((330 * S, 24 * S), "NOODLES", font=artlib.font("bangers", 40 * S), fill=(255, 120, 50, 255), anchor="ma"), 7, 1.3)
    s.glow(lambda d: d.rectangle([190 * S, 120 * S, 834 * S, 372 * S], fill=(255, 140, 70, 60)), 50, 0.35)
    return s.finish("noodle", 0.55, 5, warm=(1.04, 1.0, 0.95))

if __name__ == "__main__":
    ims = [("laundromat", laundromat()), ("cafe", cafe()), ("arcade", arcade()), ("noodle", noodle())]
    sheet = Image.new("RGB", (2048 + 60, 1024 + 60 + 80 * 2 + 60), (22, 22, 28)); d = ImageDraw.Draw(sheet)
    d.text((20, 14), "Shop-window interior cards (4 x 1024x512) · original, drawn by code · hang 0.6-1 m behind each pane", font=artlib.font("ui", 26), fill=(240, 232, 215))
    for i, (n, im) in enumerate(ims):
        x = 20 + (i % 2) * 1034; y = 70 + (i // 2) * 600 + 0
        sheet.paste(im.resize((1024, 512)), (x, y)); d.text((x, y + 520), f"interior_{n}_1024x512.png", font=artlib.font("ui", 22), fill=(200, 200, 210))
    sheet.crop((0, 0, sheet.width, 70 + 600 + 570)).save(os.path.join(OUT, "INTERIORS_SHEET.png")); print("interiors ok")
