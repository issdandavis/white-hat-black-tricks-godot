"""usage: python3 shot_sheet.py <set> <out.png> <title>  -- contact sheet of the Godot shots with real sizes under each."""
import sys, glob, json, os
from PIL import Image, ImageDraw, ImageFont
S, OUT, TITLE = sys.argv[1], sys.argv[2], sys.argv[3]
SH = f"/workspace/jules-godot-check/props_shots/{S}"; JS = f"/workspace/college-hacker-game/art-work/props/{S}"
fs = sorted(glob.glob(SH + "/*.png")); cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)
w, h = 480, 270; rows = (len(fs) + cols - 1) // cols
W = Image.new("RGB", (cols * w, rows * (h + 50) + 70), (24, 25, 29)); d = ImageDraw.Draw(W)
d.text((16, 16), TITLE, font=F(30, True), fill=(255, 204, 64))
for i, f in enumerate(fs):
    n = os.path.basename(f)[:-4]; im = Image.open(f).convert("RGB"); im.thumbnail((w - 8, h)); x, y = (i % cols) * w, 70 + (i // cols) * (h + 50)
    W.paste(im, (x + 4, y)); info = json.load(open(f"{JS}/{n}.json")); s = info["size_mm_xyz_blender"]
    d.text((x + 10, y + h + 4), n, font=F(18, True), fill=(235, 235, 235))
    d.text((x + 10, y + h + 28), f"{s[0]:.0f} × {s[1]:.0f} × {s[2]:.0f} mm   {int(info['tris']):,} tris", font=F(15), fill=(160, 170, 180))
W.save(OUT); print(OUT, W.size)
