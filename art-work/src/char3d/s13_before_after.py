"""Before/after sheets: v1 (renders/v1_before) vs v2 (renders/). Pillow."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw, ImageFont
import artlib
def font(kind, size):
    path = [v for k, v in vars(artlib).items() if isinstance(v, dict) and kind in v][0][kind]
    return ImageFont.truetype(path, size)
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../characters/renders"))
INK, BG, CORAL, GREY = (240, 236, 228), (28, 30, 36), (255, 61, 107), (170, 172, 180)
rows = [("hero_golden_hour.png", "Golden hour close-up", (0, 0, 1, 1)),
        ("expr_neutral.png", "Neutral face", (0, 0, 1, 1)),
        ("turn_1_three_quarter.png", "3/4 body", (0.18, 0.08, 0.82, 0.92)),
        ("turn_1_three_quarter.png", "Jeans folds\nand shoes", (0.30, 0.52, 0.78, 0.92))]
T = 640; pad = 24; top = 170; lab = 50
W = 2 * T + 3 * pad + 260; H = top + len(rows) * (T + pad) + 50
s = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(s)
d.text((pad, 26), "JULES 3D  ·  v1 vs v2", font=font("title", 54), fill=INK)
d.text((pad + 2, 92), "Left: v1 (this afternoon). Right: v2: hair cards, brow strands, thinner lips, cheekbones/jaw/brow ridge, asymmetry, pores, folds, new skate shoes",
       font=font("ui", 19), fill=GREY)
for i, (fn, label, crop) in enumerate(rows):
    y = top + i * (T + pad)
    for k, sub in enumerate(("v1_before", "")):
        im = Image.open(os.path.join(R, sub, fn)).convert("RGB")
        w, h = im.size; im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        im.thumbnail((T, T), Image.LANCZOS)
        x = 260 + pad + k * (T + pad)
        s.paste(im, (x + (T - im.width) // 2, y + (T - im.height) // 2))
        if i == 0:
            d.text((x + 8, top - 40), "BEFORE (v1)" if k == 0 else "AFTER (v2)", font=font("ui", 26), fill=GREY if k == 0 else CORAL)
    d.multiline_text((pad, y + 20), label, font=font("ui", 26), fill=INK)
d.text((pad, H - 36), "White Hat, Black Tricks · Graphy 2 · Blender Cycles, same lights and cameras both sides", font=font("ui", 16), fill=GREY)
s.save(os.path.join(R, "JULES_3D_BEFORE_AFTER.png")); print("WROTE JULES_3D_BEFORE_AFTER.png", s.size)
