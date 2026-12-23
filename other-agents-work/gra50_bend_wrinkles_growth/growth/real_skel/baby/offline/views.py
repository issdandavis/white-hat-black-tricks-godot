# usage: views.py OUT AGES  -> rows: front, side, three-quarter(35deg) of baby-morphed+posed stage
import os, sys, math, numpy as np
from PIL import Image, ImageDraw
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
out=sys.argv[1]; ages=[float(a) for a in sys.argv[2].split(',')]
def view3(stage, yaw, size=(420,640)):
    R=stage
    if yaw=='side': return splat(stage,'side',size)
    a=math.radians(yaw)
    rot={n: np.stack([V[:,0]*math.cos(a)+V[:,1]*math.sin(a), -V[:,0]*math.sin(a)+V[:,1]*math.cos(a), V[:,2]],1) for n,V in stage.items()}
    return splat(rot,'front',size)
rows=[]
for a in ages:
    st,s_,H=stage_np(N,a)
    morph_skull(st,a)
    if os.environ.get('POSE','1')=='1': pose_baby(st,a)
    tiles=[splat(st,'front'), view3(st,'side'), view3(st,35)]
    row=Image.new('RGB',(sum(t.width for t in tiles), tiles[0].height+24),(0,0,0))
    x=0
    for t in tiles: row.paste(t,(x,24)); x+=t.width
    ImageDraw.Draw(row).text((6,5),'age %s  front | side | three-quarter'%a, fill=(255,255,0))
    rows.append(row)
S=Image.new('RGB',(rows[0].width, sum(r.height for r in rows)),(0,0,0)); y=0
for r in rows: S.paste(r,(0,y)); y+=r.height
S.save(out)
