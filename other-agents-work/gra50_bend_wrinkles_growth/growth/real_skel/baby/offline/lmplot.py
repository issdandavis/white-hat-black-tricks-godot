import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
tiles=[]
for cb in json.loads(os.environ['COMBOS']):
  for a in [float(x) for x in os.environ.get('AGES','-0.5').split(',')]:
    exec(SRC)
    for k,v in cb.items(): ANG[k]=v
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    W,Hh=700,520
    img=splat(st,'side',size=(W,Hh)).convert('RGB')
    # replicate splat mapping
    allp=np.vstack(list(st.values()))
    u=-allp[:,1]; v=allp[:,2]
    cu=0.5*(u.min()+u.max()); span=max(v.max()-v.min(),(u.max()-u.min())*Hh/W)*1.10
    v0=0.5*(v.min()+v.max())-0.5*span; sc=Hh/span
    d=ImageDraw.Draw(img)
    cols=[(255,60,60),(60,255,60),(80,140,255),(255,255,0),(255,0,255),(0,255,255),(255,150,0),(150,80,255)]
    for i,(n,Vv) in enumerate(sorted(st.items())):
        c=Vv.mean(0); x=W/2+(-c[1]-cu)*sc; y=Hh-1-(c[2]-v0)*sc
        col=cols[i%8]; d.ellipse([x-2,y-2,x+2,y+2],fill=col)
        d.text((x+3,y-5),n.split('|')[1][:14],fill=col)
    d.text((5,5),json.dumps(cb)+' age %s'%a,fill=(255,255,255))
    tiles.append(img)
S=Image.new('RGB',(700*len(tiles),520)); x=0
for t in tiles: S.paste(t,(x,0)); x+=700
S.save(os.environ.get('OUTP','offline/lmplot.png'))
