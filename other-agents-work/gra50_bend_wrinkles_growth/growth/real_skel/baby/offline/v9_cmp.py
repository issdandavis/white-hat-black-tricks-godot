import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
src=open('offline/v9_measure.py').read()
exec(src[src.index('def P('):src.index('combos=')])
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
AGE_=float(os.environ.get('AGE','0.0'))
cases=[('../renders/baby/v8_knee150_backup/baby_growth_v7_knee150.py','OLD pose (knee +150), age '+str(AGE_)+' side'),('baby_growth.py','CURRENT pose (knee -150), age '+str(AGE_)+' side')]
tiles=[]
for bg,title in cases:
  exec(open(bg).read())
  age=float(os.environ.get('AGE','0.0'))
  st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
  hip,knee,ank,toe,pc=joints(st)
  pel=P(st,['hip bone','sacrum']); foot=P(st,['metatarsal','phalanx of foot','tarsal','calcaneus'])
  U=lambda p:-p[1]
  W,Hh=900,560
  img=splat(st,'side',size=(W,Hh)).convert('RGB')
  allp=np.vstack(list(st.values()))
  u=-allp[:,1]; v=allp[:,2]
  cu=0.5*(u.min()+u.max()); span=max(v.max()-v.min(),(u.max()-u.min())*Hh/W)*1.10
  v0=0.5*(v.min()+v.max())-0.5*span; sc=Hh/span
  XY=lambda p:(W/2+(-p[1]-cu)*sc, Hh-1-(p[2]-v0)*sc)
  d=ImageDraw.Draw(img)
  segs=[(hip,knee,(255,230,0),'thigh'),(knee,ank,(0,230,60),'shin'),(ank,toe,(60,120,255),'foot')]
  for a,b,c,nm in segs:
    d.line([XY(a),XY(b)],fill=c,width=6)
  for p,c,nm in [(hip,(255,255,0),'hip'),(knee,(255,120,0),'KNEE'),(ank,(0,255,255),'ANKLE'),(toe,(255,0,255),'toe')]:
    x,y=XY(p); d.ellipse([x-8,y-8,x+8,y+8],fill=c,outline=(0,0,0)); d.text((x+10,y-26),nm,fill=c,font=F)
  # pelvis extent along u
  pu0,pu1=U(pel).min(),U(pel).max()
  for pu in (pu1,):
    x=W/2+(pu-cu)*sc; d.line([(x,0),(x,Hh)],fill=(255,80,80),width=2); d.text((x-250,Hh-40),'pelvis far (feet-end) edge',fill=(255,120,120),font=F)
  fu1=U(foot).max()
  info='ankle is %s the knee by %.3f m (head is LEFT) | foot farthest point is %s pelvis far edge by %.3f m' % (
     'CLOSER TO HEAD than' if U(ank)<U(knee) else 'FARTHER FROM HEAD than', abs(U(knee)-U(ank)),
     'BEYOND' if fu1>pu1 else 'inside', abs(fu1-pu1))
  d.rectangle([0,0,W,64],fill=(20,20,20))
  d.text((8,4),title,fill=(255,255,255),font=F); d.text((8,34),info,fill=(255,220,120),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16))
  print(title,'|',info)
  tiles.append(img)
S=Image.new('RGB',(900,1120))
for i,t in enumerate(tiles): S.paste(t,(0,i*560))
S.save(os.environ.get('OUTP','offline/v9_side_trace_cmp.png'))
