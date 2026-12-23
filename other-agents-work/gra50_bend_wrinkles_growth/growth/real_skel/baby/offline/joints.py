import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=-0.5
st,s_,H=stage_np(N,age); morph_skull(st,age)
keys=['spine_total','neck','head_nod','shoulder_flex','shoulder_abd','elbow','hip_flex','hip_abd','knee','ankle','pelvis_tilt']
tiles=[]
for key in keys:
    saved=dict(ANG); ANG.update({k:0.0 for k in ANG}); ANG[key]=60.0
    s2={k:v.copy() for k,v in st.items()}; pose_baby(s2,age)
    ANG.clear(); ANG.update(saved)
    t=splat(s2,'side',(260,420)); tiles.append((key,t))
S=Image.new('RGB',(260*len(tiles),444),(0,0,0))
for i,(k,t) in enumerate(tiles):
    S.paste(t,(260*i,24)); ImageDraw.Draw(S).text((260*i+5,5),key+'=60',fill=(255,255,0))
S.save('offline/joints.png')
