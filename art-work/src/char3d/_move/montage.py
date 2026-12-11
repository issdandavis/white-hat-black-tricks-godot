import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]; clips = sys.argv[3:]
try: F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
except Exception: F = ImageFont.load_default()
rows = []
for c in clips:
    fs = sorted(glob.glob(os.path.join(src, c, "*.png")))
    if not fs: continue
    ims = [Image.open(f).convert("RGB") for f in fs]
    w, h = ims[0].size; cw = int(w * 0.62); x0 = (w - cw) // 2
    row = Image.new("RGB", (cw * len(ims), h), "white")
    for i, im in enumerate(ims): row.paste(im.crop((x0, 0, x0 + cw, h)), (i * cw, 0))
    d = ImageDraw.Draw(row); d.rectangle((0, 0, 230, 26), fill=(0, 0, 0)); d.text((6, 3), c, fill=(255, 255, 0), font=F)
    rows.append(row)
W = max(r.width for r in rows); H = sum(r.height for r in rows)
sheet = Image.new("RGB", (W, H), "white"); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height
sheet.save(out); print(out, sheet.size)
