import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(os.environ.get('AGE','-0.5'))
E=dict(spine_total=55, neck=20, head_nod=15, shoulder_flex=10, shoulder_abd=5, elbow=120, hip_flex=120, hip_abd=40, knee=130, ankle=20, pelvis_tilt=25)
variants=[('P',dict(E, hip_flex=150, knee=150, shoulder_flex=-20, elbow=100, shoulder_abd=10),-90,'side'),
 ('Q',dict(E, hip_flex=150, knee=150, shoulder_flex=-20, elbow=100, shoulder_abd=10, spine_total=70, neck=30),-90,'side'),
 ('R',dict(E, hip_flex=150, knee=150, shoulder_flex=-20, elbow=100, shoulder_abd=10),-90,'tq'),
 ('S roll40',dict(E, hip_flex=150, knee=150, shoulder_flex=-20, elbow=100, shoulder_abd=10),-90,'roll'),
 ('T',dict(E, hip_flex=150, knee=150, shoulder_flex=-30, elbow=80, shoulder_abd=5, spine_total=60),-100,'tq'),
]
tiles=[]
for name,v,rec,vw in variants:
    saved=dict(ANG); ANG.update(v)
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    ANG.clear(); ANG.update(saved)
    allp=np.vstack(list(st.values())); c=allp.mean(0)
    R=Rx(math.radians(rec))
    if vw=='roll': R=Ry(math.radians(40))@R
    st={n:(V-c)@R.T+c for n,V in st.items()}
    if vw=='tq':
        a=math.radians(35)
        stv={n: np.stack([V[:,0]*math.cos(a)+V[:,1]*math.sin(a), -V[:,0]*math.sin(a)+V[:,1]*math.cos(a), V[:,2]],1) for n,V in st.items()}
        second=splat(stv,'front',(330,480))
    else:
        second=splat(st,'side',(330,480))
    tiles.append((name, splat(st,'front',(330,480)), second))
S=Image.new('RGB',(660*len(tiles),504),(0,0,0))
for i,(k,f,s) in enumerate(tiles):
    S.paste(f,(660*i,24)); S.paste(s,(660*i+330,24)); ImageDraw.Draw(S).text((660*i+5,5),k,fill=(255,255,0))
S.save(os.environ.get('OUTP','offline/sweep_pose5.png'))
