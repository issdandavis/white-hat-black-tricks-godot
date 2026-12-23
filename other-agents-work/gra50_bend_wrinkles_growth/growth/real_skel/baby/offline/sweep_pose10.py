import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=-0.5
V=[('X1',{'spine_total': 20, 'neck': 5, 'head_nod': 5, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 110, 'hip_abd': 35, 'knee': 120, 'ankle': 20, 'pelvis_tilt': 30}),
 ('Y1 hip135 knee140',dict({'spine_total': 20, 'neck': 5, 'head_nod': 5, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 110, 'hip_abd': 35, 'knee': 120, 'ankle': 20, 'pelvis_tilt': 30}, hip_flex=135, knee=140)),
 ('Y2 hip150 knee150 abd20',dict({'spine_total': 20, 'neck': 5, 'head_nod': 5, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 110, 'hip_abd': 35, 'knee': 120, 'ankle': 20, 'pelvis_tilt': 30}, hip_flex=150, knee=150, hip_abd=20)),
 ('Y3 hip140 knee145 spine35',dict({'spine_total': 20, 'neck': 5, 'head_nod': 5, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 110, 'hip_abd': 35, 'knee': 120, 'ankle': 20, 'pelvis_tilt': 30}, hip_flex=140, knee=145, spine_total=35, neck=15, head_nod=10)),
 ('Y4 hip150 knee150 spine30 neck20',dict({'spine_total': 20, 'neck': 5, 'head_nod': 5, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 110, 'hip_abd': 35, 'knee': 120, 'ankle': 20, 'pelvis_tilt': 30}, hip_flex=150, knee=150, hip_abd=25, spine_total=30, neck=20, head_nod=15)),
]
tiles=[]
for name,v in V:
    saved=dict(ANG)
    if v: ANG.update(v)
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    a=math.radians(35)
    stv={n: np.stack([V_[:,0]*math.cos(a)+V_[:,1]*math.sin(a), -V_[:,0]*math.sin(a)+V_[:,1]*math.cos(a), V_[:,2]],1) for n,V_ in st.items()}
    tiles.append((name, splat(st,'front',(300,440)), splat(st,'side',(300,440)), splat(stv,'front',(300,440))))
S=Image.new('RGB',(900*len(tiles),464),(0,0,0))
for i,(k,f,s,t) in enumerate(tiles):
    S.paste(f,(900*i,24)); S.paste(s,(900*i+300,24)); S.paste(t,(900*i+600,24)); ImageDraw.Draw(S).text((900*i+5,5),k,fill=(255,255,0))
S.save('offline/sweep_pose10.png')
