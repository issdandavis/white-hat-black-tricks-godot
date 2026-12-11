"""Textures for the hobby props (punch list #15): tolex, tweed, amp grille, the original Night Owl Diner cap logo, three sci-fi model-kit box arts.
All drawn by code (numpy + Pillow). Fonts: Bangers / Cinzel / Fredoka (OFL, already in LICENSES.md)."""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/workspace/college-hacker-game/art-work/src")
import artlib
from artlib import font, hexc
OUT = "/workspace/college-hacker-game/art-work/props/textures"; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(15)
def save(a, name): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{OUT}/{name}.png")

def tolex(name, base, bumps=0.10, size=512):
    n = rng.normal(size=(size, size)); n = np.array(Image.fromarray(((n - n.min()) / np.ptp(n) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.0
    a = np.array(base)[None, None, :] * (0.88 + bumps * 2 * (n[..., None] - 0.5) * 2.2)
    save(a, name)
tolex("tolex_black", (24, 24, 26)); tolex("tolex_brown", (84, 52, 34), 0.08)

def tweed(name, base, size=512):
    y, x = np.mgrid[0:size, 0:size]
    th = 0.5 + 0.5 * np.sin(x * 1.1) * np.sin(y * 1.1)
    fl = rng.normal(size=(size, size)) * 0.18
    wf = 0.5 + 0.5 * np.sin(x * 0.2 + np.sin(y * 0.09) * 2)
    a = np.array(base)[None, None, :] * (0.62 + 0.28 * th[..., None] + 0.14 * wf[..., None] + fl[..., None])
    stripe = ((y // 64) % 8 == 0)[..., None] * np.array([-30, -12, 8])[None, None, :]
    save(a + stripe, name)
tweed("tweed_cream", (206, 186, 142))

def grille(name, base, size=512):
    y, x = np.mgrid[0:size, 0:size]
    w = 0.5 + 0.5 * np.sin(x * 1.5) * np.sin(y * 1.5); w2 = 0.5 + 0.5 * np.sin(x * 0.4 + 1.3 * np.sin(y * 0.2))
    a = np.array(base)[None, None, :] * (0.55 + 0.30 * w[..., None] + 0.12 * w2[..., None]) + rng.normal(size=(size, size, 1)) * 6
    save(a, name)
grille("amp_grille", (178, 150, 98))

# amp logo plate (original brand: STORMFRONT)
im = Image.new("RGBA", (512, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([4, 4, 507, 123], 16, fill=(190, 150, 70, 255), outline=(250, 226, 150, 255), width=5)
d.text((256, 56), "STORMFRONT", font=font("bangers", 70), fill=(35, 26, 20), anchor="mm"); d.text((256, 102), "PRACTICE AMP · 15", font=font("ui", 20, 700), fill=(60, 44, 24), anchor="mm")
im.save(f"{OUT}/amp_plate.png")

# cap logo: original Night Owl Diner owl (round badge)
def owl_logo(name, bg, fg, ac):
    S = 512; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([20, 20, S - 20, S - 20], fill=bg + (255,), outline=fg + (255,), width=12)
    cx = S // 2
    d.ellipse([cx - 108, 120, cx + 108, 330], fill=fg + (255,))                                    # body
    d.polygon([(cx - 100, 150), (cx - 78, 100), (cx - 44, 134)], fill=fg + (255,)); d.polygon([(cx + 100, 150), (cx + 78, 100), (cx + 44, 134)], fill=fg + (255,))
    for sx in (-1, 1):
        d.ellipse([cx + sx * 50 - 42, 170, cx + sx * 50 + 42, 254], fill=bg + (255,)); d.ellipse([cx + sx * 50 - 22, 190, cx + sx * 50 + 22, 234], fill=ac + (255,)); d.ellipse([cx + sx * 50 - 9, 202, cx + sx * 50 + 9, 220], fill=(20, 20, 20, 255))
    d.polygon([(cx - 14, 244), (cx + 14, 244), (cx, 276)], fill=ac + (255,))
    for k in range(3): d.arc([cx - 70 + k * 36 - 18, 288, cx - 70 + k * 36 + 18, 320], 20, 160, fill=bg + (255,), width=4)
    d.text((cx, 372), "NIGHT OWL", font=font("bangers", 64), fill=fg + (255,), anchor="mm"); d.text((cx, 428), "DINER", font=font("bangers", 56), fill=ac + (255,), anchor="mm")
    im.save(f"{OUT}/{name}.png")
owl_logo("cap_logo_cream", (36, 52, 84), (244, 236, 214), (242, 190, 70))
owl_logo("cap_logo_navy", (244, 236, 214), (36, 52, 84), (214, 90, 60))
for nm, col in (("cap_navy", (36, 52, 84)), ("cap_red", (176, 56, 50)), ("cap_cream", (224, 212, 184)), ("cap_green", (52, 98, 78)), ("cap_mustard", (206, 156, 48))):
    n = rng.normal(size=(256, 256, 1)) * 5; y, x = np.mgrid[0:256, 0:256]; tw = 6 * np.sin(x * 1.3 + y * 1.3)[..., None]
    save(np.array(col)[None, None, :] + n + tw, nm)

# model kit box arts, 3 x 1024x704 (landscape box lid, 280 x 190 mm)
def stars(d, W, H, n=240):
    for _ in range(n):
        x, y = rng.integers(0, W), rng.integers(0, H); r = rng.choice([1, 1, 2, 3]); d.ellipse([x, y, x + r, y + r], fill=(255, 255, 255, int(rng.integers(120, 255))))
def kit_art(name, title, sub, bg1, bg2, ship_fn, accent):
    W, H = 1024, 704; t = np.linspace(0, 1, H)[:, None, None]
    a = np.array(bg1)[None, None, :] * (1 - t) + np.array(bg2)[None, None, :] * t; a = a * np.ones((1, W, 1))
    im = Image.fromarray(a.astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im); stars(d, W, H)
    ship_fn(im, d, W, H)
    d.rectangle([0, 0, W, 78], fill=accent + (255,)); d.text((34, 40), title, font=font("bangers", 62), fill=(255, 252, 240), anchor="lm", stroke_width=3, stroke_fill=(20, 20, 30))
    d.rectangle([0, H - 70, W, H], fill=(18, 20, 34, 235)); d.text((34, H - 35), sub, font=font("ui", 30, 700), fill=(236, 232, 220), anchor="lm")
    d.text((W - 34, H - 35), "SNAP-FIT · NO GLUE", font=font("ui", 26, 700), fill=accent + (255,), anchor="rm")
    d.rounded_rectangle([3, 3, W - 4, H - 4], 6, outline=(255, 255, 255, 200), width=6)
    im.convert("RGB").save(f"{OUT}/{name}.png")
def ship_fighter(im, d, W, H):
    d.ellipse([560, 240, 980, 520], fill=(90, 70, 150, 120))   # a planet glow
    d.polygon([(180, 460), (520, 330), (800, 300), (520, 400)], fill=(220, 224, 232, 255), outline=(40, 46, 60, 255))
    d.polygon([(520, 330), (640, 210), (700, 214), (610, 330)], fill=(228, 74, 62, 255), outline=(40, 46, 60, 255)); d.polygon([(520, 400), (640, 520), (700, 516), (610, 392)], fill=(228, 74, 62, 255), outline=(40, 46, 60, 255))
    d.ellipse([650, 300, 740, 338], fill=(80, 170, 220, 255), outline=(40, 46, 60, 255), width=3)
    for k in range(5): d.line([(180 - k * 60, 440 + k * 6), (60 - k * 70, 440 + k * 6)], fill=(255, 190, 80, 255 - k * 45), width=10)
def ship_lander(im, d, W, H):
    d.ellipse([-100, 500, 1100, 1300], fill=(160, 148, 130, 255))
    for cx, cy, r in ((200, 560, 60), (760, 600, 90), (500, 640, 40)): d.ellipse([cx - r, cy - r * 0.4, cx + r, cy + r * 0.4], outline=(110, 100, 88, 255), width=5)
    d.polygon([(420, 420), (610, 420), (590, 300), (440, 300)], fill=(236, 226, 190, 255), outline=(50, 44, 40, 255)); d.polygon([(440, 300), (590, 300), (540, 230), (490, 230)], fill=(210, 200, 170, 255), outline=(50, 44, 40, 255))
    d.rectangle([488, 330, 542, 372], fill=(60, 120, 160, 255))
    for sx in (-1, 1): d.line([(515 + sx * 80, 420), (515 + sx * 170, 520)], fill=(200, 200, 205, 255), width=10); d.ellipse([515 + sx * 170 - 24, 510, 515 + sx * 170 + 24, 530], fill=(200, 200, 205, 255))
def ship_mech(im, d, W, H):
    d.ellipse([-200, 520, 1300, 1000], fill=(60, 40, 90, 255))
    d.rectangle([420, 250, 600, 400], fill=(228, 190, 70, 255), outline=(40, 40, 50, 255), width=4); d.ellipse([456, 150, 566, 252], fill=(228, 190, 70, 255), outline=(40, 40, 50, 255), width=4)
    d.rectangle([484, 190, 540, 210], fill=(80, 220, 200, 255))
    for sx in (-1, 1):
        d.rectangle([515 + sx * 130 - 36, 262, 515 + sx * 130 + 36, 420], fill=(210, 74, 70, 255), outline=(40, 40, 50, 255), width=4)
        d.rectangle([515 + sx * 62 - 34, 400, 515 + sx * 62 + 34, 600], fill=(60, 70, 120, 255), outline=(40, 40, 50, 255), width=4)
    d.polygon([(220, 430), (360, 160), (400, 176), (270, 450)], fill=(180, 200, 230, 255), outline=(40, 40, 50, 255))
kit_art("kit_art_starhawk", "STARHAWK", "1/144 · Interceptor", (14, 18, 52), (70, 40, 110), ship_fighter, (226, 78, 64))
kit_art("kit_art_lander", "MOONHOP", "1/72 · Lunar Lander", (10, 12, 30), (30, 36, 70), ship_lander, (240, 170, 50))
kit_art("kit_art_mech", "IRON KESTREL", "1/100 · Walker", (20, 12, 44), (58, 30, 90), ship_mech, (60, 190, 170))
print("hobby textures ok")
