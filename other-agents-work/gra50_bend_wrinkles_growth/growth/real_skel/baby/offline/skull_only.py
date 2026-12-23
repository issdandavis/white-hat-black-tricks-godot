import os, sys, numpy as np
from PIL import Image
src = open('offline/solid_preview.py').read().split("if __name__")[0]
exec(src)
st,s,H=stage_np(N,-0.5)
P=parts(st)
head=P[('cranium','C')]+P[('face','C')]
b={n:st[n] for n in head}
tiles=[splat(b,'front',(500,600)), splat(b,'side',(500,600))]
morph_skull(st,-0.5)
a={n:st[n] for n in head}
tiles+=[splat(a,'front',(500,600)), splat(a,'side',(500,600))]
pose_baby(st,-0.5)
c={n:st[n] for n in head}
tiles+=[splat(c,'front',(500,600)), splat(c,'side',(500,600))]
S=Image.new('RGB',(3000,600))
for i,t in enumerate(tiles): S.paste(t,(i*500,0))
S.save('offline/skull_only.png')
