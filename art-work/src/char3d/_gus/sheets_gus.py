"""Gus* turnaround (4 views) and expression (4 faces) sheets (Pillow), from characters/renders/gus/*.png.
usage: python3 _gus/sheets_gus.py <out_dir>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PIL import Image, ImageDraw, ImageFont
import artlib
def font(kind, size):
    path = [v for k, v in vars(artlib).items() if isinstance(v, dict) and kind in v][0][kind]
    return ImageFont.truetype(path, size)
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../characters/renders/gus"))
OUT = sys.argv[1]
INK, BG, SUB, BRASS = (240, 236, 228), (28, 30, 36), (170, 172, 180), (168, 132, 58)
pad, top, lab = 24, 120, 54
# expressions 4 across
faces = [("deadpan", "exp_deadpan", "his default: believes every word"), ("smirk", "exp_smirk", "...and knows it's funny"),
         ("laugh", "exp_laugh", "the goose story"), ("shock", "exp_shock", "\"a very confused moose\"")]
T = 600; W = 4 * T + 5 * pad; H = top + T + lab + 2 * pad + 40
s = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(s)
d.text((pad, 28), "GUS*  ·  3D expression set", font=font("title", 54), fill=INK)
d.text((pad + 2, 92), "Blender Cycles, three-point studio light. Blend shapes in gus.glb (the same 38 names as Jules); the mustache follows every shape.", font=font("ui", 22), fill=SUB)
for i, (n, key, cap) in enumerate(faces):
    im = Image.open(os.path.join(R, f"expr_{n}.png")).convert("RGB").resize((T, T), Image.LANCZOS)
    x = pad + i * (T + pad); y = top + pad
    s.paste(im, (x, y)); d.rectangle([x, y + T, x + T, y + T + lab], fill=(38, 41, 48))
    d.text((x + 16, y + T + 6), n.upper(), font=font("ui", 26), fill=BRASS if n == "smirk" else INK)
    d.text((x + 16, y + T + 34), cap, font=font("ui", 15), fill=SUB)
    d.text((x + T - 16, y + T + 12), key, font=font("ui", 18), fill=(150, 152, 160), anchor="ra")
d.text((pad, H - 36), "White Hat, Black Tricks · Graphy 2 · Dec 9, 2026 · MakeHuman CC0 base, our shaping, clothes and shaders · PEYTON TO REVIEW", font=font("ui", 18), fill=(120, 122, 130))
s.save(os.path.join(OUT, "GUS_3D_EXPRESSIONS.png")); print("WROTE GUS_3D_EXPRESSIONS.png")
views = [("turn_0_front", "FRONT"), ("turn_1_three_quarter", "3/4"), ("turn_2_side", "SIDE"), ("turn_3_back", "BACK")]
tw, th = 520, 845; W = 4 * tw + 5 * pad; H = top + th + lab + 2 * pad + 40
s = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(s)
d.text((pad, 28), "GUS*  ·  the last-bus driver  ·  3D turnaround  ·  PEYTON TO REVIEW", font=font("title", 50), fill=INK)
d.text((pad + 2, 92), "Navy wool skipper's cap (brass ship's-wheel pin), grey push-broom mustache, transit-blue shirt, navy knit vest, charcoal trousers, black work shoes, steel watch. 1.76 m, A-pose", font=font("ui", 20), fill=SUB)
for i, (f, n) in enumerate(views):
    im = Image.open(os.path.join(R, f + ".png")).convert("RGB").resize((tw, th), Image.LANCZOS)
    x = pad + i * (tw + pad); y = top + pad
    s.paste(im, (x, y)); d.rectangle([x, y + th, x + tw, y + th + lab], fill=(38, 41, 48))
    d.text((x + 16, y + th + 10), n, font=font("ui", 30), fill=INK)
d.rectangle([W - pad - 30, 40, W - pad, 70], fill=BRASS)
d.text((W - pad - 40, 44), "brass = the one accent", font=font("ui", 20), fill=SUB, anchor="ra")
d.text((pad, H - 36), "White Hat, Black Tricks · Graphy 2 · Dec 9, 2026 · 57,172 tris · 55-bone rig · 38 face shapes · MakeHuman CC0 base, our shaping, clothes and shaders", font=font("ui", 18), fill=(120, 122, 130))
s.save(os.path.join(OUT, "GUS_3D_TURNAROUND.png")); print("WROTE GUS_3D_TURNAROUND.png")
