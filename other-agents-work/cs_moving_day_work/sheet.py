import sys, os
from PIL import Image, ImageDraw
out = sys.argv[1]; fs = sys.argv[2:]; W = 420; cols = 3
ims = []
for f in fs:
    im = Image.open(f).convert("RGB"); im = im.resize((W, int(im.height * W / im.width))); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 200, 16], fill=(0, 0, 0)); d.text((3, 2), os.path.basename(f)[:30], fill=(255, 255, 0)); ims.append(im)
h = max(i.height for i in ims); rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (W * cols, h * rows), (40, 40, 40))
for k, im in enumerate(ims): S.paste(im, ((k % cols) * W, (k // cols) * h))
S.save(out)
