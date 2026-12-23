import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
combos=json.loads(os.environ['COMBOS'])
ages=[float(a) for a in os.environ.get('AGES','-0.5,0.0').split(',')]
W,Hh=[int(x) for x in os.environ.get("TILE","360,300").split(",")]
rows=[]
for cb in combos:
    tiles=[]
    for a in ages:
        exec(SRC)
        for k,v in cb.items():
            if k in ANG: ANG[k]=v
        if 'recline' in cb: RECLINE=cb['recline']
        st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
        tiles.append(splat(st,'side',size=(W,Hh)))
    rows.append((cb,tiles))
S=Image.new('RGB',(W*len(ages),Hh*len(rows)),(0,0,0)); d=ImageDraw.Draw(S)
for i,(cb,tiles) in enumerate(rows):
    for j,t in enumerate(tiles): S.paste(t,(j*W,i*Hh))
    d.text((4,i*Hh+4),json.dumps(cb),fill=(255,220,80))
S.save(os.environ.get('OUTP','offline/sweep_curl3.png'))
