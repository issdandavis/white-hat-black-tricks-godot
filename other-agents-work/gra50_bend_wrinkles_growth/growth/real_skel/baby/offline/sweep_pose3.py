import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(os.environ.get('AGE','-0.5'))
E=dict(spine_total=55, neck=20, head_nod=15, shoulder_flex=10, shoulder_abd=5, elbow=120, hip_flex=120, hip_abd=40, knee=130, ankle=20, pelvis_tilt=25)
variants=[('current',None,0),
 ('E',E,0),
 ('E head up',dict(E, neck=-10, head_nod=-15),0),
 ('E head up, spine 40',dict(E, spine_total=40, neck=-15, head_nod=-20),0),
 ('E back35 head up',dict(E, neck=-5, head_nod=-10),-35),
 ('E back50',E,-50),
 ('E back50 head tuck',dict(E, neck=30, head_nod=20),-50),
]
tiles=[]
for name,v,rec in variants:
    saved=dict(ANG)
    if v: ANG.update(v)
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    if rec:
        R=Rx(math.radians(rec)); allp=np.vstack(list(st.values())); c=allp.mean(0)
        st={n:(V-c)@R.T+c for n,V in st.items()}
    tiles.append((name, splat(st,'front',(330,480)), splat(st,'side',(330,480))))
S=Image.new('RGB',(660*len(tiles),504),(0,0,0))
for i,(k,f,s) in enumerate(tiles):
    S.paste(f,(660*i,24)); S.paste(s,(660*i+330,24)); ImageDraw.Draw(S).text((660*i+5,5),k,fill=(255,255,0))
S.save('offline/sweep_pose3.png')
