# 19:45 PT Dec 20: side view with leg bones coloured: femur red, tibia/fibula green, foot blue, humerus yellow, forearm cyan
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
def col_of(n):
    l=n.lower()
    if 'femur' in l or 'patella' in l: return (230,40,40)
    if 'tibia' in l or 'fibula' in l: return (40,200,60)
    if any(k in l for k in ['metatarsal','talus','calcaneus','phalanx of foot','toe','foot']): return (40,80,240)
    if 'humerus' in l: return (240,210,30)
    if 'radius' in l or 'ulna' in l: return (0,220,230)
    if 'hand' in l or 'metacarpal' in l or 'phalanx' in l: return (230,60,230)
    return None
tiles=[]
combos=json.loads(os.environ.get('COMBOS','[{}]'))
for cb in combos:
  for a in [float(x) for x in os.environ.get('AGES','-0.5,0.0').split(',')]:
    exec(SRC)
    for k,v in cb.items():
        if k in ANG: ANG[k]=v
        elif k in ANG_CRAWL: pass
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    W,Hh=700,520
    img=splat(st,'side',size=(W,Hh)).convert('RGB')
    allp=np.vstack(list(st.values()))
    u=-allp[:,1]; v=allp[:,2]
    cu=0.5*(u.min()+u.max()); span=max(v.max()-v.min(),(u.max()-u.min())*Hh/W)*1.10
    v0=0.5*(v.min()+v.max())-0.5*span; sc=Hh/span
    A=np.asarray(img).copy()
    # painter: draw coloured bones by projecting their dense points
    for n,Vv in st.items():
        c=col_of(n)
        if c is None: continue
        P=dense(n,Vv,4)
        x=(W/2+(-P[:,1]-cu)*sc).astype(int); y=(Hh-1-(P[:,2]-v0)*sc).astype(int)
        ok=(x>=0)&(x<W)&(y>=0)&(y<Hh)
        A[y[ok],x[ok]]=c
    img=Image.fromarray(A); d=ImageDraw.Draw(img)
    d.text((5,5),json.dumps(cb)+' age %s'%a,fill=(255,255,255))
    d.text((5,Hh-15),'femur red, shin green, foot blue, upper arm yellow, forearm cyan, hand magenta',fill=(255,255,255))
    tiles.append(img)
cols=int(os.environ.get('COLS',str(len(tiles))))
rows=(len(tiles)+cols-1)//cols
S=Image.new('RGB',(700*cols,520*rows)); 
for i,t in enumerate(tiles): S.paste(t,((i%cols)*700,(i//cols)*520))
S.save(os.environ.get('OUTP','offline/legmark.png'))
