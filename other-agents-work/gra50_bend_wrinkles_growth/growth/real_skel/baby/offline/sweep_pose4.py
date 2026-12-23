import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(os.environ.get('AGE','-0.5'))
E=dict(spine_total=55, neck=20, head_nod=15, shoulder_flex=10, shoulder_abd=5, elbow=120, hip_flex=120, hip_abd=40, knee=130, ankle=20, pelvis_tilt=25)
variants=[('E back90',E,-90,0),
 ('K back90',dict(E, hip_flex=140, knee=140, shoulder_flex=40, elbow=110, shoulder_abd=15),-90,0),
 ('L back90',dict(E, hip_flex=150, knee=150, shoulder_flex=60, elbow=120, shoulder_abd=20, spine_total=45),-90,0),
 ('M back90',dict(E, hip_flex=145, knee=145, shoulder_flex=45, elbow=130, shoulder_abd=30, neck=30, head_nod=25),-90,0),
 ('N back80',dict(E, hip_flex=145, knee=145, shoulder_flex=45, elbow=120, shoulder_abd=25),-80,0),
 ('O back90 roll',dict(E, hip_flex=145, knee=145, shoulder_flex=45, elbow=120, shoulder_abd=25),-90,35),
]
tiles=[]
for name,v,rec,roll in variants:
    saved=dict(ANG); ANG.update(v)
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    allp=np.vstack(list(st.values())); c=allp.mean(0)
    R=Rx(math.radians(rec))
    if roll: R=Ry(math.radians(roll))@R
    st={n:(V-c)@R.T+c for n,V in st.items()}
    tiles.append((name, splat(st,'front',(330,480)), splat(st,'side',(330,480))))
S=Image.new('RGB',(660*len(tiles),504),(0,0,0))
for i,(k,f,s) in enumerate(tiles):
    S.paste(f,(660*i,24)); S.paste(s,(660*i+330,24)); ImageDraw.Draw(S).text((660*i+5,5),k,fill=(255,255,0))
S.save(os.environ.get('OUTP','offline/sweep_pose4.png'))
