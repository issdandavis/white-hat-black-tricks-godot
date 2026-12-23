import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
exec(open(os.environ.get('BG','baby_growth.py')).read())
src=open('offline/v9_measure.py').read()
exec(src[src.index('def P('):src.index('combos=')])
age=float(os.environ.get('AGE','0.0'))
st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
hip,knee,ank,toe,pc=joints(st)
im=Image.open(os.environ['IMG']).convert('RGB'); a=np.asarray(im).astype(int)
m=np.abs(a-a[5,5]).sum(2)>25
ys,xs=np.where(m)
allp=np.vstack(list(st.values()))
# side: screen x = -y (u), screen y = z
U=lambda p:-p[1]
# fit: map model bbox to pixel bbox

mu=np.array([U(p) for p in allp]); mz=allp[:,2]
# pixel bbox of render
px0,px1,py0,py1=xs.min(),xs.max(),ys.min(),ys.max()
sx=(px1-px0)/(mu.max()-mu.min()); sy=(py1-py0)/(mz.max()-mz.min())
print('scale',sx,sy, im.size)
s=min(sx,sy)
# assume uniform scale; center
cx=0.5*(px0+px1); cu=0.5*(mu.min()+mu.max()); cz=0.5*(mz.min()+mz.max()); cy=0.5*(py0+py1)
d=ImageDraw.Draw(im)
for nm,p,c in [('hip',hip,(255,255,0)),('knee',knee,(255,120,0)),('ankle',ank,(0,255,255)),('toe',toe,(255,0,255)),('pelvis',pc,(0,255,0))]:
    x=cx+(U(p)-cu)*s; y=cy-(p[2]-cz)*s
    d.ellipse([x-7,y-7,x+7,y+7],outline=c,width=3); d.text((x+8,y-6),nm,fill=c)
pts=[(cx+(U(p)-cu)*s, cy-(p[2]-cz)*s) for p in (hip,knee,ank,toe)]
d.line(pts,fill=(255,40,40),width=2)
im.crop((max(px0-15,0),max(py0-15,0),px1+15,py1+15)).save(os.environ['OUTP'])
