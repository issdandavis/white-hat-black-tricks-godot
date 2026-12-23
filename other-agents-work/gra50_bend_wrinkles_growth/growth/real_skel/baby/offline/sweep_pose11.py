import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=-0.5
V=[('Z0 E-legs arms X1',{'spine_total': 55, 'neck': 20, 'head_nod': 15, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 120, 'hip_abd': 40, 'knee': 130, 'ankle': 20, 'pelvis_tilt': 25}),
 ('Z1 +head up',dict({'spine_total': 55, 'neck': 20, 'head_nod': 15, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 120, 'hip_abd': 40, 'knee': 130, 'ankle': 20, 'pelvis_tilt': 25}, neck=-5, head_nod=-10)),
 ('Z2 +head up spine40',dict({'spine_total': 55, 'neck': 20, 'head_nod': 15, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 120, 'hip_abd': 40, 'knee': 130, 'ankle': 20, 'pelvis_tilt': 25}, spine_total=40, neck=-5, head_nod=-10)),
 ('Z3 hip140',dict({'spine_total': 55, 'neck': 20, 'head_nod': 15, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 120, 'hip_abd': 40, 'knee': 130, 'ankle': 20, 'pelvis_tilt': 25}, hip_flex=140, knee=140, neck=-5, head_nod=-10)),
 ('Z4 hip140 spine35',dict({'spine_total': 55, 'neck': 20, 'head_nod': 15, 'shoulder_flex': -30, 'shoulder_abd': 8, 'elbow': 60, 'hip_flex': 120, 'hip_abd': 40, 'knee': 130, 'ankle': 20, 'pelvis_tilt': 25}, hip_flex=140, knee=140, spine_total=35, neck=0, head_nod=-5)),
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
S.save('offline/sweep_pose11.png')
