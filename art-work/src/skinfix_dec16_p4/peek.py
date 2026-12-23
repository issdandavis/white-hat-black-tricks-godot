import sys
from PIL import Image
# peek.py out.png cols crop(l,t,r,b as fractions) img...
out=sys.argv[1]; cols=int(sys.argv[2]); cr=[float(x) for x in sys.argv[3].split(",")]; ps=sys.argv[4:]
ims=[]
for p in ps:
    im=Image.open(p).convert("RGB"); w,h=im.size; im=im.crop((int(cr[0]*w),int(cr[1]*h),int(cr[2]*w),int(cr[3]*h))); ims.append(im)
W=max(i.width for i in ims); H=max(i.height for i in ims); rows=(len(ims)+cols-1)//cols
sh=Image.new("RGB",(W*cols,H*rows))
for k,i in enumerate(ims): sh.paste(i,((k%cols)*W,(k//cols)*H))
s=min(1.0,1400/sh.width); sh=sh.resize((int(sh.width*s),int(sh.height*s))); sh.save(out)
