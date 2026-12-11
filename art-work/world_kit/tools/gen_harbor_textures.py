"""Harbor + job-building textures (ours; text set in OFL Google fonts, rasterised). python3 gen_harbor_textures.py"""
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
KIT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); OUT = os.path.join(KIT, "textures", "harbor"); os.makedirs(OUT, exist_ok=True)
GF = "/usr/share/fonts/truetype/sand-box/google/"
F = lambda n, s: ImageFont.truetype(GF + n, s)
PAC, BEB, BUN, FRE = "Pacifico/Pacifico-Regular.ttf", "Bebas Neue/BebasNeue-Regular.ttf", "Bungee/Bungee-Regular.ttf", "Fredoka/Fredoka-VariableFont_wdth,wght.ttf"
def ctext(d, xy, t, f, fill, stroke=0, sf=None):
    b = d.textbbox((0, 0), t, font=f, stroke_width=stroke); d.text((xy[0] - (b[2] - b[0]) / 2 - b[0], xy[1] - (b[3] - b[1]) / 2 - b[1]), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf)
def grain(im, amt=10, seed=1):
    random.seed(seed); px = im.load(); w, h = im.size
    for _ in range(w * h // 6):
        x, y = random.randrange(w), random.randrange(h); c = px[x, y]; k = random.randint(-amt, amt)
        px[x, y] = tuple(max(0, min(255, v + k)) for v in c[:3]) + tuple(c[3:])
    return im
# 1. cafe sign: cream board, teal border, script name + gull + cup
im = Image.new("RGB", (1024, 256), "#F3E6C8"); d = ImageDraw.Draw(im)
d.rounded_rectangle((8, 8, 1015, 247), 40, outline="#1F6F6B", width=14); d.rounded_rectangle((30, 30, 993, 225), 28, outline="#C9583B", width=4)
ctext(d, (505, 106), "Gull & Grind", F(PAC, 92), "#1F4F57", 3, "#F3E6C8")
ctext(d, (505, 200), "COFFEE  ·  PASTRY  ·  TOAST", F(BEB, 44), "#C9583B")
# gull (two arcs) and cup
d.arc((52, 92, 102, 132), 200, 340, "#1F4F57", 7); d.arc((96, 92, 146, 132), 200, 340, "#1F4F57", 7)
d.rounded_rectangle((878, 96, 938, 160), 10, fill="#C9583B"); d.arc((924, 108, 966, 148), 270, 90, "#C9583B", 9)
for k in range(3): d.arc((886 + k * 16, 58, 902 + k * 16, 90), 90, 270, "#1F4F57", 4)
grain(im, 8, 2).save(os.path.join(OUT, "sign_gull_grind.png"))
# 2. auto shop sign: enamel red with checker strip
im = Image.new("RGB", (1024, 256), "#B8322A"); d = ImageDraw.Draw(im)
for i in range(0, 1024, 32):
    for j, y in enumerate((0, 224)):
        d.rectangle((i, y, i + 31, y + 31), fill="#F2F0E8" if (i // 32 + j) % 2 == 0 else "#1C1C1E")
ctext(d, (512, 108), "HOOKLINE AUTO", F(BUN, 104), "#F2F0E8", 4, "#1C1C1E")
ctext(d, (512, 186), "TIRES · BRAKES · HONEST FIXES", F(BEB, 46), "#FFD34D")
grain(im, 8, 3).save(os.path.join(OUT, "sign_hookline_auto.png"))
# 3. cafe menu chalkboard (interior)
im = Image.new("RGB", (512, 384), "#24302C"); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 511, 383), outline="#8A6A44", width=18)
ctext(d, (256, 60), "Today", F(PAC, 56), "#F4EFE2")
items = [("Drip", "2.50"), ("Latte", "4.25"), ("Fog Cutter", "4.75"), ("Toast + jam", "3.00"), ("Kelp Bar", "2.75")]
for k, (a, b) in enumerate(items):
    d.text((50, 120 + k * 48), a, font=F(FRE, 34), fill="#F4EFE2"); d.text((380, 120 + k * 48), b, font=F(FRE, 34), fill="#FFD9A0")
grain(im.filter(ImageFilter.GaussianBlur(0.6)), 14, 4).save(os.path.join(OUT, "cafe_menu_board.png"))
# 4. auto shop wall: pegboard + poster atlas (2 cells): left pegboard, right "NO SMOKING / BAY 1"
im = Image.new("RGB", (512, 256), "#B99B6E"); d = ImageDraw.Draw(im)
for x in range(8, 256, 16):
    for y in range(8, 256, 16): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill="#6E5636")
d.rectangle((256, 0, 511, 255), fill="#F2D33C"); ctext(d, (384, 80), "BAY 1", F(BUN, 70), "#1C1C1E"); ctext(d, (384, 180), "MIND THE LIFT", F(BEB, 40), "#1C1C1E")
grain(im, 10, 5).save(os.path.join(OUT, "auto_wall_atlas.png"))
# 5. ferry hull name board + windows strip
im = Image.new("RGB", (1024, 128), "#F2F2EE"); d = ImageDraw.Draw(im); ctext(d, (512, 64), "M/V  SALT KESTREL", F(BEB, 96), "#1F4F3A")
im.save(os.path.join(OUT, "ferry_name.png"))
im = Image.new("RGB", (512, 64), "#1A2228"); d = ImageDraw.Draw(im)
for x in range(6, 512, 32): d.rectangle((x, 12, x + 22, 46), fill="#FFD9A0" if (x // 32) % 3 else "#9FB4C0")
im.save(os.path.join(OUT, "ferry_windows.png"))
# 6. light tower lantern band, checker floor tile (cafe), shop floor (epoxy, oil stains)
im = Image.new("RGB", (256, 256), "#E9E2D2"); d = ImageDraw.Draw(im)
for i in range(8):
    for j in range(8):
        if (i + j) % 2: d.rectangle((i * 32, j * 32, i * 32 + 31, j * 32 + 31), fill="#2E4A48")
grain(im, 10, 6).save(os.path.join(OUT, "cafe_floor_checker.png"))
im = Image.new("RGB", (512, 512), "#8E9294"); d = ImageDraw.Draw(im); random.seed(7)
for _ in range(26):
    x, y, r = random.randrange(512), random.randrange(512), random.randint(10, 46); d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(58 + random.randint(-8, 8), 60, 62))
d.line((0, 256, 512, 256), fill="#E0C23A", width=10)
grain(im.filter(ImageFilter.GaussianBlur(5)), 12, 8).save(os.path.join(OUT, "shop_floor_epoxy.png"))
print(sorted(os.listdir(OUT)))
