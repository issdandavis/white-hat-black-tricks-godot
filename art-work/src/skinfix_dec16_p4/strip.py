import sys,os
from PIL import Image
out=sys.argv[1]; ps=open(out+".list").read().split("\n")
ims=[Image.open(p).convert("RGB") for p in ps]; im=Image.new("RGB",(sum(i.width for i in ims),ims[0].height))
x=0
for i in ims: im.paste(i,(x,0)); x+=i.width
im.save(out); [os.remove(p) for p in ps]; os.remove(out+".list")
