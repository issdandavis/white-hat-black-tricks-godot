import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
H_=json.loads(os.environ['HIPS']); K_=json.loads(os.environ['KNEES'])
base=json.loads(os.environ.get('BASE','{}'))
age=float(os.environ.get('AGE','-0.5'))
W,Hh=380,300
S=Image.new('RGB',(W*len(K_),Hh*len(H_)),(0,0,0)); d=ImageDraw.Draw(S)
for i,h in enumerate(H_):
  for j,k in enumerate(K_):
    exec(SRC)
    for kk,v in base.items(): ANG[kk]=v
    ANG['hip_flex']=h; ANG['knee']=k
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    S.paste(splat(st,'side',size=(W,Hh)),(j*W,i*Hh))
    d.text((j*W+4,i*Hh+4),'hip %s knee %s'%(h,k),fill=(255,220,80))
S.save(os.environ.get('OUTP','offline/grid.png'))
