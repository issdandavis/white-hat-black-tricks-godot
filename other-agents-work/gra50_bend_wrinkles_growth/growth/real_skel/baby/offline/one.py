import os, sys, math, numpy as np, json
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
v=json.loads(os.environ['POSEV']); rec=float(os.environ.get('REC','-90')); roll=float(os.environ.get('ROLL','0'))
ages=[float(a) for a in os.environ.get('AGES','-0.5').split(',')]
tiles=[]
for age in ages:
  for cond,data in (('normal',N),):
    saved=dict(ANG); ANG.update(v)
    st,s_,H=stage_np(data,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    if rec:
        allp=np.vstack(list(st.values())); c=allp.mean(0)
        R=Rx(math.radians(rec))
        if roll: R=Rz(math.radians(roll))@R
        st={n:(V-c)@R.T+c for n,V in st.items()}
    a=math.radians(35)
    stv={n: np.stack([V[:,0]*math.cos(a)+V[:,1]*math.sin(a), -V[:,0]*math.sin(a)+V[:,1]*math.cos(a), V[:,2]],1) for n,V in st.items()}
    t=[splat(st,'front',(420,560)), splat(st,'side',(420,560)), splat(stv,'front',(420,560))]
    row=Image.new('RGB',(1260,584),(0,0,0))
    for i,x in enumerate(t): row.paste(x,(420*i,24))
    ImageDraw.Draw(row).text((5,5),'age %s front|side|tq'%age,fill=(255,255,0))
    tiles.append(row)
S=Image.new('RGB',(1260,584*len(tiles)),(0,0,0))
for i,r in enumerate(tiles): S.paste(r,(0,584*i))
S.save(os.environ.get('OUTP','offline/one.png'))
