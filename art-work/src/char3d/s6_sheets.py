"""Assemble the 3D turnaround and expression sheets (Pillow). usage: python3 s6_sheets.py [jules|mara|theo]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw, ImageFont
import artlib
F = artlib.FONTS if hasattr(artlib, "FONTS") else None
def font(kind, size):
    path = [v for k, v in vars(artlib).items() if isinstance(v, dict) and kind in v][0][kind]
    return ImageFont.truetype(path, size)
CH = sys.argv[1] if len(sys.argv) > 1 else "jules"
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../characters/renders" + ("" if CH == "jules" else "/" + CH)))
NAME = CH.upper()
ACCENT = (168, 50, 108) if CH == "mara" else (217, 166, 42) if CH == "theo" else (255, 61, 107)
INK, BG, CORAL, GOLD = (240, 236, 228), (28, 30, 36), (255, 61, 107), (255, 204, 64)

# expressions 3x2
names = ["neutral", "smirk", "laugh", "shock", "deadpan", "worried"]
T = 600; pad = 24; top = 120; lab = 54
W = 3 * T + 4 * pad; H = top + 2 * (T + lab) + 3 * pad + 40
s = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(s)
d.text((pad, 28), f"{NAME}{'*' if CH == 'theo' else ''}  ·  3D expression set", font=font("title", 54), fill=INK)
d.text((pad + 2, 92), f"Blender Cycles, three-point studio light. Blend shapes exp_<name> in {CH}.glb (same 38 names as Jules)", font=font("ui", 22), fill=(170, 172, 180))
for i, n in enumerate(names):
    im = Image.open(os.path.join(R, f"expr_{n}.png")).convert("RGB").resize((T, T), Image.LANCZOS)
    x = pad + (i % 3) * (T + pad); y = top + pad + (i // 3) * (T + lab + pad)
    s.paste(im, (x, y))
    d.rectangle([x, y + T, x + T, y + T + lab], fill=(38, 41, 48))
    d.text((x + 16, y + T + 10), n.upper(), font=font("ui", 30), fill=ACCENT if n == "smirk" else INK)
    d.text((x + T - 16, y + T + 14), f"exp_{n}" if n != "neutral" else "(no keys)", font=font("ui", 20), fill=(150, 152, 160), anchor="ra")
d.text((pad, H - 36), "White Hat, Black Tricks · Graphy 2 · MakeHuman CC0 base, our shaping, clothes and shaders", font=font("ui", 18), fill=(120, 122, 130))
s.save(os.path.join(R, f"{NAME}_3D_EXPRESSIONS.png")); print("WROTE", f"{NAME}_3D_EXPRESSIONS.png")

# turnaround 4 views
views = [("turn_0_front", "FRONT"), ("turn_1_three_quarter", "3/4"), ("turn_2_side", "SIDE"), ("turn_3_back", "BACK")]
tw, th = 520, 845
W = 4 * tw + 5 * pad; H = top + th + lab + 2 * pad + 40
s = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(s)
d.text((pad, 28), ("MARA  ·  3D turnaround, default look" if CH == "mara" else "THEO*  ·  3D turnaround, default look  ·  PEYTON TO REVIEW" if CH == "theo" else f"{NAME}  ·  3D turnaround, default look"), font=font("title", 54), fill=INK)
d.text((pad + 2, 92), ("Rust henley, sleeves pushed up, olive canvas cafe apron, dark indigo jeans, mauve-grey canvas low-tops, dark-brown bun with muted cherry tips. 1.66 m, A-pose" if CH == "mara" else "Sage-green tee, khaki shorts, faded-coral canvas sneakers, shoulder-length black hair, braided gold wrist cord and gold laces. 1.84 m, A-pose" if CH == "theo" else "Charcoal hoodie, dark jeans, plain skate shoes, navy cap, dark backpack with one coral zip pull. 1.80 m, A-pose"), font=font("ui", 22), fill=(170, 172, 180))
for i, (f, n) in enumerate(views):
    im = Image.open(os.path.join(R, f + ".png")).convert("RGB").resize((tw, th), Image.LANCZOS)
    x = pad + i * (tw + pad); y = top + pad
    s.paste(im, (x, y))
    d.rectangle([x, y + th, x + tw, y + th + lab], fill=(38, 41, 48))
    d.text((x + 16, y + th + 10), n, font=font("ui", 30), fill=INK)
d.rectangle([W - pad - 30, 40, W - pad, 70], fill=ACCENT)
d.text((W - pad - 40, 44), ("magenta hair tie = the one accent" if CH == "mara" else "gold = the one accent" if CH == "theo" else "coral = the one accent"), font=font("ui", 20), fill=(170, 172, 180), anchor="ra")
d.text((pad, H - 36), "White Hat, Black Tricks · Graphy 2 · MakeHuman CC0 base, our shaping, clothes and shaders", font=font("ui", 18), fill=(120, 122, 130))
s.save(os.path.join(R, f"{NAME}_3D_TURNAROUND.png")); print("WROTE", f"{NAME}_3D_TURNAROUND.png")
