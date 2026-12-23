import os, sys, math, numpy as np
from PIL import Image, ImageDraw
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
out=sys.argv[1]; ages=[float(a) for a in sys.argv[2].split(',')]
def view3(stage, yaw, size):
    if yaw=='side': return splat(stage,'side',size)
    a=math.radians(yaw)
    rot={n: np.stack([V[:,0]*math.cos(a)+V[:,1]*math.sin(a), -V[:,0]*math.sin(a)+V[:,1]*math.cos(a), V[:,2]],1) for n,V in stage.items()}
    return splat(rot,'front',size)
rows=[]
for a in ages:
    st,s_,H=stage_np(N,a); morph_skull(st,a); pi=pose_baby(st,a); m=measure(st)
    print(a, pi, {k: round(v,3) for k,v in m.items()})
    sz=(360,420) if a<=1.5 else (300,560)
    tiles=[splat(st,'front',sz), view3(st,'side',sz), view3(st,35,sz)]
    row=Image.new('RGB',(sum(t.width for t in tiles), sz[1]+24),(0,0,0)); x=0
    for t in tiles: row.paste(t,(x,24)); x+=t.width
    ImageDraw.Draw(row).text((6,5),'age %s  front | side | three-quarter  curl %.2f'%(a, pi['curl']), fill=(255,255,0))
    rows.append(row)
S=Image.new('RGB',(max(r.width for r in rows), sum(r.height for r in rows)),(0,0,0)); y=0
for r in rows: S.paste(r,(0,y)); y+=r.height
S.save(out)
