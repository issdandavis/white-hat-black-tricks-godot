import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(os.environ.get('AGE','-0.5'))
P0=dict(spine_total=55, neck=20, head_nod=15, shoulder_flex=-20, shoulder_abd=10, elbow=100, hip_flex=150, hip_abd=40, knee=150, ankle=20, pelvis_tilt=25)
V=[('P',P0,-90),
 ('U1 hip160 abd15',dict(P0, hip_flex=160, hip_abd=15, knee=150),-90),
 ('U2 hip170 abd10 knee140',dict(P0, hip_flex=170, hip_abd=10, knee=140),-90),
 ('U3 hip150 abd10 knee120 spine70',dict(P0, hip_flex=150, hip_abd=10, knee=120, spine_total=70, neck=30, head_nod=20),-90),
 ('U4 hip165 abd20 knee155 spine65',dict(P0, hip_flex=165, hip_abd=20, knee=155, spine_total=65, neck=30, head_nod=25),-90),
 ('U5 hip175 abd15 knee150',dict(P0, hip_flex=175, hip_abd=15, knee=150, spine_total=60, pelvis_tilt=35),-90),
]
tiles=[]
for name,v,rec in V:
    saved=dict(ANG); ANG.update(v)
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    allp=np.vstack(list(st.values())); c=allp.mean(0)
    R=Rx(math.radians(rec))
    st={n:(V_-c)@R.T+c for n,V_ in st.items()}
    tiles.append((name, splat(st,'front',(330,480)), splat(st,'side',(330,480))))
S=Image.new('RGB',(660*len(tiles),504),(0,0,0))
for i,(k,f,s) in enumerate(tiles):
    S.paste(f,(660*i,24)); S.paste(s,(660*i+330,24)); ImageDraw.Draw(S).text((660*i+5,5),k,fill=(255,255,0))
S.save('offline/sweep_pose6.png')
