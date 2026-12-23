import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
A_=json.loads(os.environ['ROWS']); B_=json.loads(os.environ['COLS'])
ra=os.environ['ROWK']; ck=os.environ['COLK']
base=json.loads(os.environ.get('BASE','{}'))
age=float(os.environ.get('AGE','-0.5'))
W,Hh=380,300
S=Image.new('RGB',(W*len(B_),Hh*len(A_)),(0,0,0)); d=ImageDraw.Draw(S)
for i,a in enumerate(A_):
  for j,b in enumerate(B_):
    exec(SRC)
    for kk,v in base.items(): ANG[kk]=v
    ANG[ra]=a; ANG[ck]=b
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    S.paste(splat(st,'side',size=(W,Hh)),(j*W,i*Hh))
    d.text((j*W+4,i*Hh+4),'%s %s %s %s'%(ra,a,ck,b),fill=(255,220,80))
S.save(os.environ.get('OUTP','offline/grid.png'))
