#!/usr/bin/env python3
import os
from PIL import Image, ImageDraw, ImageFont

R = "/workspace/day-at-the-skatepark/renders"
W, H = 1920, 1080
TW, TH = 960, 540

def load_font(size, bold=True):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

canvas = Image.new("RGB", (W, H), (14, 18, 22))
draw = ImageDraw.Draw(canvas)

panels = [
    ("render_morning.png",       (0,   0),   "MORNING · Marine Mist (8:15 AM)"),
    ("render_golden_hour.png",   (960, 0),   "GOLDEN HOUR · Strait Sunset (6:40 PM)"),
    ("render_dusk.png",          (0,   540), "DUSK · Harbor Twilight & Mixed Lamps (8:25 PM)"),
    ("render_props_closeup.png", (960, 540), "LIVING-TOWN CORNER · Skate Shack, Festoons, Crowd NPCs"),
]

f_lbl = load_font(22, bold=True)
for fname, (ox, oy), label in panels:
    im = Image.open(f"{R}/{fname}").convert("RGB").resize((TW, TH), Image.Resampling.LANCZOS)
    canvas.paste(im, (ox, oy))
    # Subtle dark pill badge at top-left of each tile
    tw = int(draw.textlength(label, font=f_lbl))
    pad_x, pad_y = 14, 8
    box = [ox + 16, oy + 14, ox + 16 + tw + pad_x * 2, oy + 14 + 28 + pad_y * 2]
    # Semi-transparent dark overlay
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle(box, radius=8, fill=(10, 14, 18, 195), outline=(232, 206, 162, 180), width=2)
    od.text((ox + 16 + pad_x, oy + 14 + pad_y + 1), label, fill=(248, 244, 234, 255), font=f_lbl)
    canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(canvas)

# Crisp hairline dividers
draw.line([(960, 0), (960, H)], fill=(20, 24, 30), width=4)
draw.line([(0, 540), (W, 540)], fill=(20, 24, 30), width=4)

out = f"{R}/render_skatepark_day_quad.png"
canvas.save(out, optimize=True)
print("Saved", out, canvas.size)
