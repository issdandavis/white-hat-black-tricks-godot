# colour the actual bone groups and project onto the Blender side render with the same bbox mapping
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
exec(open('baby_growth.py').read())
age=float(os.environ.get('AGE','-0.5'))
st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
groups={'femur':((255,220,0),['femur','patella']),'shin':((0,230,60),['tibia','fibula']),'foot':((60,120,255),['tarsal','metatarsal','phalanx of foot','calcaneus','talus']),
        'arm':((255,60,60),['humerus','radius','ulna']),'hand':((255,140,0),['metacarpal','phalanx of hand','carpal'])}
def grp(n):
    ln=n.lower()
    for g,(c,keys) in groups.items():
        if any(k in ln for k in keys):
            if g=='foot' and 'hand' in ln: continue
            return g
    return None
allp=np.vstack(list(st.values()))
U=lambda p:-p[1]
img=Image.open(os.environ['IMG']).convert('RGB'); a=np.asarray(img).astype(int)
m=np.abs(a-a[5,5]).sum(2)>25; ys,xs=np.where(m)
px0,px1,py0,py1=xs.min(),xs.max(),ys.min(),ys.max()
mu=-allp[:,1]; mz=allp[:,2]
sx=(px1-px0)/(mu.max()-mu.min()); sy=(py1-py0)/(mz.max()-mz.min()); s=0.5*(sx+sy)
cx=0.5*(px0+px1); cu=0.5*(mu.min()+mu.max()); cz=0.5*(mz.min()+mz.max()); cy=0.5*(py0+py1)
print('scale',sx,sy)
# darken render, paint groups
arr=np.asarray(img).astype(float)*0.45
for n,V in st.items():
    g=grp(n)
    if not g: continue
    c=np.array(groups[g][0],float)
    px=(cx+(-V[:,1]-cu)*s).astype(int); py=(cy-(V[:,2]-cz)*s).astype(int)
    ok=(px>=0)&(px<img.width)&(py>=0)&(py<img.height)
    arr[py[ok],px[ok]]=c
out=Image.fromarray(arr.astype(np.uint8))
d=ImageDraw.Draw(out)
d.text((5,5),'yellow femur | green tibia/fibula | blue foot | red arm | orange hand',fill=(255,255,255))
out.crop((max(px0-10,0),max(py0-10,0),px1+10,py1+10)).save(os.environ['OUTP'])
for n in sorted(st):
    if grp(n) in ('shin','foot'): print(n)
