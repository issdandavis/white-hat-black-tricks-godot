"""Contact sheet of Godot check screenshots: python3 godot_sheet.py <dir> <char> <out.png>"""
import sys, os
from PIL import Image, ImageDraw
d, c, out = sys.argv[1:4]
names = ["face", "face_smirk", "idle", "idle_relaxed", "walk", "run", "skate_push", "skate_push_back"]
ims = [(n, Image.open(os.path.join(d, f"v3_{c}_{n}.png")).convert("RGB").resize((450, 450))) for n in names if os.path.exists(os.path.join(d, f"v3_{c}_{n}.png"))]
W = Image.new("RGB", (450 * 4, 480 * ((len(ims) + 3) // 4)), (20, 20, 24)); dr = ImageDraw.Draw(W)
for i, (n, im) in enumerate(ims):
    x, y = (i % 4) * 450, (i // 4) * 480; W.paste(im, (x, y + 30)); dr.text((x + 10, y + 8), f"Godot 4.7 - {c} - {n}", fill=(230, 230, 230))
W.save(out); print(out, W.size)
