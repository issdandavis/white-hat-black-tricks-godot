"""Jules v2 vs v3 before/after: Blender close-up, Godot face (baked face texture set), Godot skate push (board), hero."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw, ImageFont
import artlib
def font(kind, size):
    path = [v for k, v in vars(artlib).items() if isinstance(v, dict) and kind in v][0][kind]
    return ImageFont.truetype(path, size)
A = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
R = os.path.join(A, "characters/renders"); G = os.path.join(A, "proposed_for_gamer_grok/characters_3d/ingame_check/shots")
INK, BG, CORAL, GREY = (240, 236, 228), (28, 30, 36), (255, 61, 107), (170, 172, 180)
rows = [(os.path.join(R, "v2_before/closeup_face.png"), os.path.join(R, "closeup_face.png"), "Blender close-up\n(skin redness map,\nhair strand texture)", (0, 0, 1, 1)),
        (os.path.join(G, "v2_face_v2.png"), os.path.join(G, "v3_jules_face.png"), "Godot 4.7 face\n(new 2K face set:\nalbedo, normal,\nroughness, SSS)", (0.15, 0.12, 0.85, 0.82)),
        (os.path.join(G, "v2_skate_push.png"), os.path.join(G, "v3_jules_skate_push.png"), "Godot skate push\n(board added,\nfeet locked)", (0.1, 0.25, 0.9, 1.0)),
        (os.path.join(R, "v2_before/hero_golden_hour.png"), os.path.join(R, "hero_golden_hour.png"), "Golden hour", (0, 0, 1, 0.8))]
T = 620; pad = 24; top = 170
W = 2 * T + 3 * pad + 280; H = top + len(rows) * (T + pad) + 50
s = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(s)
d.text((pad, 26), "JULES 3D  ·  v2 vs v3", font=font("title", 54), fill=INK)
d.text((pad + 2, 92), "v3: own 2K face texture set with a redness/SSS map, strand hair texture with anisotropic shine, foot-locked mocap, skate board, relaxed idle",
       font=font("ui", 19), fill=GREY)
for i, (a, b, label, crop) in enumerate(rows):
    y = top + i * (T + pad)
    for k, fn in enumerate((a, b)):
        im = Image.open(fn).convert("RGB"); w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h))); im.thumbnail((T, T), Image.LANCZOS)
        x = 280 + pad + k * (T + pad); s.paste(im, (x + (T - im.width) // 2, y + (T - im.height) // 2))
        if i == 0: d.text((x + 8, top - 40), "BEFORE (v2)" if k == 0 else "AFTER (v3)", font=font("ui", 26), fill=GREY if k == 0 else CORAL)
    d.multiline_text((pad, y + 20), label, font=font("ui", 24), fill=INK)
d.text((pad, H - 36), "White Hat, Black Tricks · Graphy 2 · same lights and cameras both sides", font=font("ui", 16), fill=GREY)
out = os.path.join(R, "JULES_3D_BEFORE_AFTER_V3.png"); s.save(out); print("WROTE", out, s.size)
