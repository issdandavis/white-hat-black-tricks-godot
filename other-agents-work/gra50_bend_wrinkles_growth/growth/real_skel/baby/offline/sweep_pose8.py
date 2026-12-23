import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=-0.5
V=[('current',None),
 ('W1',dict(spine_total=20, neck=5, head_nod=5, shoulder_flex=25, shoulder_abd=8, elbow=100, hip_flex=110, hip_abd=35, knee=120, ankle=20, pelvis_tilt=30)),
 ('W2',dict(spine_total=25, neck=0, head_nod=0, shoulder_flex=30, shoulder_abd=10, elbow=110, hip_flex=120, hip_abd=40, knee=130, ankle=20, pelvis_tilt=40)),
 ('W3',dict(spine_total=30, neck=10, head_nod=5, shoulder_flex=20, shoulder_abd=10, elbow=120, hip_flex=125, hip_abd=45, knee=135, ankle=25, pelvis_tilt=45)),
 ('W4',dict(spine_total=15, neck=0, head_nod=0, shoulder_flex=35, shoulder_abd=10, elbow=100, hip_flex=115, hip_abd=40, knee=125, ankle=20, pelvis_tilt=35)),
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
S.save('offline/sweep_pose8.png')
