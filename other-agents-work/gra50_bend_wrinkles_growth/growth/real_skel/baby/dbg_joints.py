from np_stage import *
from PIL import Image, ImageDraw
exec(open('baby_growth.py').read())
exec('def splat' + open('preview.py').read().split('def splat')[1].split('\nages =')[0])
st,s,H=stage_np(N,-0.5)
morph_skull(st,-0.5)
base={k:v.copy() for k,v in st.items()}
keys=['spine_total','neck','head_nod','shoulder_flex','shoulder_abd','elbow','hip_flex','hip_abd','knee','ankle','pelvis_tilt']
tiles=[]
for key in keys:
    saved=dict(ANG); ANG.update({k:0.0 for k in ANG}); ANG[key]=saved[key]
    s2={k:v.copy() for k,v in base.items()}
    pose_baby(s2,-0.5)
    tiles.append(splat(s2,'side'))
    ANG.clear(); ANG.update(saved)
S=Image.new('RGB',(sum(t.width for t in tiles), 540),(0,0,0)); x=0
for t,key in zip(tiles,keys):
    S.paste(t,(x,20)); ImageDraw.Draw(S).text((x+5,3),key,fill=(255,255,255)); x+=t.width
S.save('dbg_joints.png')
