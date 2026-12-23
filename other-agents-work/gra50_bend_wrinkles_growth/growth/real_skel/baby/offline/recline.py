import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=-0.5
base=dict(spine_total=55, neck=20, head_nod=15, shoulder_flex=10, shoulder_abd=5, elbow=120, hip_flex=120, hip_abd=40, knee=130, ankle=20, pelvis_tilt=25)
tests=[('E recline0',base,0),('E back30',base,-30),('E back45',base,-45),('E back60',base,-60),('E back75',base,-75),('E back90',base,-90)]
tiles=[]
for name,v,rec in tests:
    saved=dict(ANG); ANG.update(v)
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    if rec:
        a=math.radians(rec); R=Rx(a)   # rotate about x
        allp=np.vstack(list(st.values())); c=allp.mean(0)
        st={n:(V-c)@R.T+c for n,V in st.items()}
    tiles.append((name, splat(st,'front',(330,480)), splat(st,'side',(330,480))))
S=Image.new('RGB',(660*len(tiles),504),(0,0,0))
for i,(k,f,s) in enumerate(tiles):
    S.paste(f,(660*i,24)); S.paste(s,(660*i+330,24)); ImageDraw.Draw(S).text((660*i+5,5),k,fill=(255,255,0))
S.save('offline/recline.png')
