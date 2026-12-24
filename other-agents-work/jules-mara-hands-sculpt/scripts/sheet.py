import sys
from PIL import Image
out=sys.argv[1]; rows=[r.split(',') for r in sys.argv[2:]]
ims=[[Image.open(f) for f in r] for r in rows]
W,H=ims[0][0].size
sheet=Image.new('RGB',(W*max(len(r) for r in ims),H*len(ims)))
for ri,r in enumerate(ims):
    for ci,im in enumerate(r): sheet.paste(im,(ci*W,ri*H))
sheet.save(out)
