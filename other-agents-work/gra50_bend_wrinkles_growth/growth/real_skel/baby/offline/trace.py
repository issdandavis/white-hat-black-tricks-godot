# 20:05 PT Dec 20: side view with leg joints traced: hip, knee, ankle, toe, plus shoulder/elbow/wrist
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open(os.environ.get('BG','baby_growth.py')).read()
def P(st,keys,s='Left'):
    return np.vstack([v for n,v in st.items() if any(k in n.lower() for k in keys) and (s in n or s=='')])
def joints(st):
    fem=P(st,['femur']); pel=P(st,['hip bone','sacrum']); tib=P(st,['tibia'])
    pc=pel.mean(0)
    d=np.linalg.norm(fem-pc,axis=1); hip=fem[d<np.percentile(d,3)].mean(0)
    d2=np.linalg.norm(fem-hip,axis=1); knee=fem[d2>np.percentile(d2,97)].mean(0)
    d3=np.linalg.norm(tib-knee,axis=1); ank=tib[d3>np.percentile(d3,97)].mean(0)
    foot=P(st,['metatarsal','phalanx of foot','distal phalanx of the foot'])
    d4=np.linalg.norm(foot-ank,axis=1); toe=foot[d4>np.percentile(d4,90)].mean(0)
    return hip,knee,ank,toe
tiles=[]
combos=json.loads(os.environ.get('COMBOS','[{}]'))
ages=[float(x) for x in os.environ.get('AGES','-0.5').split(',')]
W,Hh=[int(x) for x in os.environ.get('TILE','520,400').split(',')]
for cb in combos:
  for a in ages:
    src=SRC
    if 'RECL_START' in cb:
        src=src.replace('smoothstep(-0.02, ','smoothstep(%s, '%cb['RECL_START'])
    if 'RECL_END' in cb:
        src=src.replace(', 0.7, age))', ', %s, age))'%cb['RECL_END'])
    exec(src)
    for k,v in cb.items():
        if k in ANG: ANG[k]=v
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    img=splat(st,'side',size=(W,Hh)).convert('RGB')
    allp=np.vstack(list(st.values()))
    u=-allp[:,1]; v=allp[:,2]
    cu=0.5*(u.min()+u.max()); span=max(v.max()-v.min(),(u.max()-u.min())*Hh/W)*1.10
    v0=0.5*(v.min()+v.max())-0.5*span; sc=Hh/span
    XY=lambda p:(W/2+(-p[1]-cu)*sc, Hh-1-(p[2]-v0)*sc)
    d=ImageDraw.Draw(img)
    hip,knee,ank,toe=joints(st)
    pts=[XY(p) for p in (hip,knee,ank,toe)]
    d.line(pts,fill=(255,40,40),width=3)
    for (x,y),c,lab in zip(pts,[(255,255,0),(255,120,0),(0,255,255),(255,0,255)],['hip','knee','ankle','toe']):
        d.ellipse([x-5,y-5,x+5,y+5],fill=c); d.text((x+6,y+4),lab,fill=c)
    # pelvis extent marker: pelvis centre
    pel=P(st,['hip bone','sacrum']).mean(0); x,y=XY(pel); d.rectangle([x-4,y-4,x+4,y+4],outline=(0,255,0),width=2)
    d.text((5,5),json.dumps(cb)+' age %s'%a,fill=(255,255,255))
    tiles.append(img)
cols=int(os.environ.get('COLS',str(len(tiles))))
rows=(len(tiles)+cols-1)//cols
S=Image.new('RGB',(W*cols,Hh*rows))
for i,t in enumerate(tiles): S.paste(t,((i%cols)*W,(i//cols)*Hh))
S.save(os.environ.get('OUTP','offline/trace.png'))
