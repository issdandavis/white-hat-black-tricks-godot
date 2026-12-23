import sys
from PIL import Image
# quad.py out.png crop(x0,y0,x1,y1 fractions) img1 img2 ...  -> horizontal strip
out = sys.argv[1]; cr = [float(v) for v in sys.argv[2].split(",")]; ims = []
for p in sys.argv[3:]:
    im = Image.open(p).convert("RGB"); W, H = im.size
    ims.append(im.crop((int(cr[0]*W), int(cr[1]*H), int(cr[2]*W), int(cr[3]*H))))
w = sum(i.width for i in ims); h = max(i.height for i in ims)
s = Image.new("RGB", (w, h)); x = 0
for i in ims: s.paste(i, (x, 0)); x += i.width
s.save(out)
