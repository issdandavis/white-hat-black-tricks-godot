import sys, os, re, numpy as np
from PIL import Image, ImageDraw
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
def sel(st,keys,side='Left'):
    return np.vstack([V for n,V in st.items() if n.split('|')[1].startswith(side) and any(k in n.lower() for k in keys)])
age=float(os.environ.get('AGE','-0.5'))
combos=[tuple(float(v) for v in x.split(',')) for x in os.environ['C'].split(';')]
tiles=[]
for hf,kn,an in combos:
    s2=re.sub(r'hip_flex=[-\d.]+, hip_abd=[-\d.]+, knee=[-\d.]+, ankle=[-\d.]+', 'hip_flex=%g, hip_abd=%g, knee=%g, ankle=%g'%(hf,float(os.environ.get('ABD','25')),kn,an), src, count=1)
    assert s2!=src
    G_=dict(globals()); exec(s2,G_)
    st,s_,H=stage_np(N,age); G_['morph_skull'](st,age); G_['pose_baby'](st,age)
    fem=sel(st,['femur']); tib=sel(st,['tibia']); pel=np.vstack([V for n,V in st.items() if 'hip bone' in n.lower() or 'sacrum' in n.lower()])
    foot=sel(st,['tarsal','metatarsal','phalanx of foot','calcaneus','talus'])
    pc=pel.mean(0)
    d=np.linalg.norm(fem-pc,axis=1); hip=fem[d<np.percentile(d,3)].mean(0)
    d2=np.linalg.norm(fem-hip,axis=1); knee=fem[d2>np.percentile(d2,97)].mean(0)
    d3=np.linalg.norm(tib-knee,axis=1); ank=tib[d3>np.percentile(d3,97)].mean(0)
    d4=np.linalg.norm(foot-ank,axis=1); toe=foot[d4>np.percentile(d4,90)].mean(0)
    shin=np.linalg.norm(ank-knee)
    U=lambda p:-p[1]
    dap=np.linalg.norm(ank-pc)
    print('hip %g knee %g ankle %g | ankle-pelvis %.4f / shin %.4f = %.2f | ankle headward of knee %+.4f (%.2f shin) | toe-pelvis %.4f | ankle-pelvis horiz %+.4f vert %+.4f'%(hf,kn,an,dap,shin,dap/shin,U(knee)-U(ank),(U(knee)-U(ank))/shin,np.linalg.norm(toe-pc),U(pc)-U(ank),ank[2]-pc[2]))
    W,Hh=700,330; img=np.zeros((Hh,W,3),np.uint8)+40
    allp=np.vstack(list(st.values())); mu=-allp[:,1]; s=min((W-40)/(mu.max()-mu.min()),(Hh-40)/(allp[:,2].max()-allp[:,2].min()))
    cu=0.5*(mu.min()+mu.max()); cz=0.5*(allp[:,2].min()+allp[:,2].max())
    for n,V in sorted(st.items(), key=lambda kv: gcol(kv[0]) is not None):
        c=gcol(n) or (190,190,190)
        px=(W/2+(-V[:,1]-cu)*s).astype(int); py=(Hh/2-(V[:,2]-cz)*s).astype(int)
        img[py,px]=c; img[np.clip(py+1,0,Hh-1),px]=c
    t=Image.fromarray(img); ImageDraw.Draw(t).text((5,5),'hip %g knee %g ankle %g  ank-pel/shin %.2f'%(hf,kn,an,dap/shin),fill=(255,255,255)); tiles.append(t)
cols=2; rows=(len(tiles)+1)//2
S=Image.new('RGB',(700*cols,330*rows))
for i,t in enumerate(tiles): S.paste(t,(700*(i%cols),330*(i//cols)))
S.save(os.environ['OUTP'])
