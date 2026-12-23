import sys, os, re, numpy as np
from PIL import Image
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
src=open('baby_growth.py').read()
groups=[((255,220,0),['femur','patella']),((0,230,60),['tibia','fibula']),((60,120,255),['tarsal','metatarsal','phalanx of foot','calcaneus','talus']),
        ((255,60,60),['humerus','radius','ulna']),((255,140,0),['metacarpal','phalanx of hand','carpal'])]
def gcol(n):
    ln=n.lower()
    for c,ks in groups:
        if any(k in ln for k in ks):
            if c==(60,120,255) and 'hand' in ln: continue
            return c
combos=[(float(a),float(b),float(c)) for a,b,c in [x.split(',') for x in os.environ.get('C','90,-20,150').split(';')]]
tiles=[]
for sf,sa,el in combos:
    s2=re.sub(r'shoulder_flex=[-\d.]+, shoulder_abd=[-\d.]+, elbow=[-\d.]+,\n           hip_flex=125', 'shoulder_flex=%g, shoulder_abd=%g, elbow=%g,\n           hip_flex=125'%(sf,sa,el), src, count=1)
    assert s2!=src
    G_=dict(globals()); exec(s2,G_)
    st,s_,H=stage_np(N,-0.5); G_['morph_skull'](st,-0.5); G_['pose_baby'](st,-0.5)
    W,Hh=700,330; img=np.zeros((Hh,W,3),np.uint8)+40
    allp=np.vstack(list(st.values())); mu=-allp[:,1]; s=min((W-40)/(mu.max()-mu.min()),(Hh-40)/(allp[:,2].max()-allp[:,2].min()))
    cu=0.5*(mu.min()+mu.max()); cz=0.5*(allp[:,2].min()+allp[:,2].max())
    for n,V in sorted(st.items(), key=lambda kv: gcol(kv[0]) is not None):
        c=gcol(n) or (190,190,190)
        px=(W/2+(-V[:,1]-cu)*s).astype(int); py=(Hh/2-(V[:,2]-cz)*s).astype(int)
        img[py,px]=c; img[np.clip(py+1,0,Hh-1),px]=c
    tiles.append(Image.fromarray(img))
S=Image.new('RGB',(700,330*len(tiles)))
for i,t in enumerate(tiles): S.paste(t,(0,330*i))
S.save(os.environ['OUTP']); print(combos)
