import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(os.environ.get('AGE','-0.5'))
variants=[
 dict(name='current'),
 dict(name='E', spine_total=55, neck=20, head_nod=15, shoulder_flex=10, shoulder_abd=5, elbow=120, hip_flex=120, hip_abd=40, knee=130, ankle=20, pelvis_tilt=25),
 dict(name='F', spine_total=65, neck=25, head_nod=20, shoulder_flex=-10, shoulder_abd=5, elbow=130, hip_flex=130, hip_abd=45, knee=140, ankle=20, pelvis_tilt=35),
 dict(name='G', spine_total=45, neck=20, head_nod=20, shoulder_flex=0, shoulder_abd=10, elbow=110, hip_flex=125, hip_abd=50, knee=135, ankle=30, pelvis_tilt=45),
 dict(name='H', spine_total=75, neck=30, head_nod=15, shoulder_flex=20, shoulder_abd=0, elbow=140, hip_flex=135, hip_abd=45, knee=145, ankle=20, pelvis_tilt=30),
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
