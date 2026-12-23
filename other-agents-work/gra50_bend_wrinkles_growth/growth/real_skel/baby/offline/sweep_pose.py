import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(os.environ.get('AGE','-0.5'))
variants=[
 dict(name='current'),
 dict(name='A curl', spine_total=55, neck=25, head_nod=20, shoulder_flex=45, shoulder_abd=10, elbow=110, hip_flex=115, hip_abd=35, knee=120, ankle=25, pelvis_tilt=20),
 dict(name='B deep', spine_total=70, neck=30, head_nod=25, shoulder_flex=60, shoulder_abd=15, elbow=120, hip_flex=125, hip_abd=40, knee=135, ankle=30, pelvis_tilt=30),
 dict(name='C', spine_total=60, neck=20, head_nod=30, shoulder_flex=30, shoulder_abd=20, elbow=130, hip_flex=130, hip_abd=45, knee=140, ankle=30, pelvis_tilt=40),
 dict(name='D', spine_total=80, neck=35, head_nod=20, shoulder_flex=70, shoulder_abd=10, elbow=100, hip_flex=120, hip_abd=40, knee=130, ankle=20, pelvis_tilt=35),
]
rows=[]
for v in variants:
    saved=dict(ANG)
    for k,val in v.items():
        if k!='name': ANG[k]=val
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    tiles=[splat(st,'front',(360,520)), splat(st,'side',(360,520))]
    row=Image.new('RGB',(720,544),(0,0,0)); row.paste(tiles[0],(0,24)); row.paste(tiles[1],(360,24))
    ImageDraw.Draw(row).text((5,5), v['name']+' '+str({k:v[k] for k in v if k!='name'}), fill=(255,255,0))
    rows.append(row)
S=Image.new('RGB',(720*len(rows),544),(0,0,0))
for i,r in enumerate(rows): S.paste(r,(720*i,0))
S.save(os.environ.get('OUTP','offline/sweep_pose.png'))
