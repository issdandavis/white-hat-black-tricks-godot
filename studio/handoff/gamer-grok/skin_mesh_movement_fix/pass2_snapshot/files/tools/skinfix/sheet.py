import sys,glob,os
from PIL import Image,ImageDraw
# sheet.py out.png w img1 img2 ...  (grid, 3 per row, each scaled to width w)
out=sys.argv[1]; w=int(sys.argv[2]); ims=[p for p in sys.argv[3:] if os.path.exists(p)]
tiles=[]
for p in ims:
    im=Image.open(p).convert('RGB'); h=int(im.height*w/im.width); im=im.resize((w,h)); d=ImageDraw.Draw(im); d.rectangle([0,0,w,16],fill=(0,0,0)); d.text((4,2),os.path.basename(p)[:-4],fill=(255,255,255)); tiles.append(im)
cols=3; rows=(len(tiles)+cols-1)//cols; th=max(t.height for t in tiles)
S=Image.new('RGB',(cols*w,rows*th),(20,20,20))
for i,t in enumerate(tiles): S.paste(t,((i%cols)*w,(i//cols)*th))
S.save(out); print(out,S.size)
