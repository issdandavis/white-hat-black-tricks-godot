import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
combos=json.loads(os.environ['COMBOS']); tiles=[]
for cb in combos:
  exec(open('baby_growth.py').read())
  for k,v in cb.items(): ANG[k]=v
  row=[]
  for age in (-0.5,0.0):
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    img=splat(st,'side',size=(620,300)).convert('RGB')
    ImageDraw.Draw(img).text((5,5),json.dumps(cb)+' age %s'%age,fill=(255,255,255),font=F)
    row.append(img)
  t=Image.new('RGB',(1240,300)); t.paste(row[0],(0,0)); t.paste(row[1],(620,0)); tiles.append(t)
S=Image.new('RGB',(1240,300*len(tiles)))
for i,t in enumerate(tiles): S.paste(t,(0,300*i))
S.save(os.environ['OUTP'])
