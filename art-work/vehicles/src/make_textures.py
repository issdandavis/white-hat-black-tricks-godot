# Textures for the Harbor End vehicle pack (system python + PIL) - original procedural models built in Blender 5.3 (headless).
# Run: /workspace/gamedev/tools/blender/blender-5.3.0-linux-x64/blender -b --factory-startup -P build_vehicles.py
# Output: ../glb/*.glb, ../textures/*.png, ../src/build_stats.json
# Authoring frame = game frame: +Z forward, +Y up, origin = footprint centre on the ground.
# (The Harbor State loop bus is authored +X forward to match the placeholder bus node - see note.md.)
import math, json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, ".."))
GLB = os.path.join(OUT, "glb"); TEX = os.path.join(OUT, "textures")
os.makedirs(GLB, exist_ok=True); os.makedirs(TEX, exist_ok=True)
FONT = "/usr/share/fonts/truetype/sand-box/google/Noto Sans/NotoSans-VariableFont_wdth,wght.ttf"

def srgb(c):
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)

# ------------------------------------------------------------------ textures
def font(px, bold=True):
    f = ImageFont.truetype(FONT, px)
    try:
        f.set_variation_by_name("Bold" if bold else "Regular")
    except Exception:
        pass
    return f

def dest_sign(path, text, w=1024, h=192, led=(255, 172, 36), bg=(12, 10, 8)):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    px = int(h * 0.60); f = font(px)
    while d.textlength(text, font=f) > w * 0.92:
        px -= 2; f = font(px)
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, h * 0.5), text, font=f, fill=led, anchor="lm")
    grid = Image.new("L", (w, h), 255); gd = ImageDraw.Draw(grid)
    for x in range(0, w, 4): gd.line([(x, 0), (x, h)], fill=90)
    for y in range(0, h, 4): gd.line([(0, y), (w, y)], fill=90)
    im = Image.composite(im, Image.new("RGB", (w, h), bg), grid)
    im.save(path)

def plate(path, text, w=512, h=256):
    im = Image.new("RGB", (w, h), (232, 234, 228)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w - 7, h - 7], 18, outline=(30, 60, 110), width=8)
    d.text((w / 2, 36), "HARBOR END", font=font(40), fill=(30, 60, 110), anchor="mt")
    d.text((w / 2, h * 0.62), text, font=font(96), fill=(28, 44, 84), anchor="mm")
    im.save(path)

def side_logo(path, w=1024, h=256):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc([20, 60, 150, 190], 200, 340, fill=(16, 86, 98, 255), width=16)
    d.arc([110, 60, 240, 190], 200, 340, fill=(16, 86, 98, 255), width=16)
    d.text((270, 34), "HARBOR TRANSIT", font=font(92), fill=(16, 86, 98, 255))
    d.text((274, 150), "Harbor State Loop  \u00b7  ride the last bus", font=font(50, False), fill=(60, 70, 74, 255))
    im.save(path)

def van_logo(path, w=1024, h=256):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 50, 200, 210], 24, outline=(40, 70, 120, 255), width=14)
    d.line([(30, 105), (200, 105)], fill=(40, 70, 120, 255), width=12)
    d.text((240, 40), "HARBOR PARCEL", font=font(96), fill=(40, 70, 120, 255))
    d.text((244, 156), "same-day \u00b7 rain or shine", font=font(50, False), fill=(60, 70, 90, 255))
    im.save(path)

dest_sign(os.path.join(TEX, "bus_dest_front.png"), "HARBOR STATE \u00b7 LOOP")
dest_sign(os.path.join(TEX, "bus_dest_side.png"), "12  CAMPUS", w=512, h=128)
plate(os.path.join(TEX, "plate_bus.png"), "HT 1207")
plate(os.path.join(TEX, "plate_car.png"), "HRB 042")
side_logo(os.path.join(TEX, "bus_side_logo.png"))
van_logo(os.path.join(TEX, "van_side_logo.png"))

print("textures ok")
