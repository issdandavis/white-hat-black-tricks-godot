import sys, glob
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; cols = int(sys.argv[2]); items = sys.argv[3:]  # file=label
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
tiles = []
for it in items:
    f, lab = it.split("=")
    im = Image.open(f).convert("RGB"); w, h = im.size
    im = im.crop((int(w * 0.3), 0, int(w * 0.7), h)).resize((int(w * 0.4 * 0.6), int(h * 0.6)))
    d = ImageDraw.Draw(im); d.rectangle((0, 0, im.width, 28), fill=(0, 0, 0)); d.text((6, 3), lab, fill=(255, 230, 0), font=F)
    tiles.append(im)
tw, th = tiles[0].size; rows = (len(tiles) + cols - 1) // cols
S = Image.new("RGB", (tw * cols, th * rows), "white")
for i, t in enumerate(tiles): S.paste(t, ((i % cols) * tw, (i // cols) * th))
S.save(out); print(out, S.size)
