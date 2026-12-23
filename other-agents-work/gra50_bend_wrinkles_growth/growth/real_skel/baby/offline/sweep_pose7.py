import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=-0.5
U=dict(spine_total=55, neck=20, head_nod=15, shoulder_flex=-20, shoulder_abd=10, elbow=100, hip_flex=170, hip_abd=10, knee=140, ankle=20, pelvis_tilt=25)
V=[('U2',U,-90),
 ('A1 sf-60',dict(U, shoulder_flex=-60),-90),
 ('A2 sf-90',dict(U, shoulder_flex=-90),-90),
 ('A3 sf+20 el60',dict(U, shoulder_flex=20, elbow=60),-90),
 ('A4 sf-45 el140 abd30',dict(U, shoulder_flex=-45, elbow=140, shoulder_abd=30),-90),
 ('A5 sf-70 el120',dict(U, shoulder_flex=-70, elbow=120, shoulder_abd=20),-90),
]
tiles=[]
for name,v,rec in V:
    saved=dict(ANG); ANG.update(v)
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    allp=np.vstack(list(st.values())); c=allp.mean(0)
    R=Rx(math.radians(rec))
    st={n:(V_-c)@R.T+c for n,V_ in st.items()}
    tiles.append((name, splat(st,'front',(300,420)), splat(st,'side',(300,420))))
S=Image.new('RGB',(600*len(tiles),444),(0,0,0))
for i,(k,f,s) in enumerate(tiles):
    S.paste(f,(600*i,24)); S.paste(s,(600*i+300,24)); ImageDraw.Draw(S).text((600*i+5,5),k,fill=(255,255,0))
S.save('offline/sweep_pose7.png')
