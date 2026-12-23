import os, sys, math, numpy as np
from PIL import Image, ImageDraw
__file__='offline/solid_preview.py'
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
age=float(os.environ.get('AGE','-0.5'))
curl_amount=lambda a: 1.0
recline_amount=lambda a: 1.0
g={}; exec(open(sys.argv[2]).read(), g); V=g['V'] if 'V' in g else [v for v in g.values() if isinstance(v,list)][0]
tiles=[]
for name,v,rec in V:
    saved=dict(ANG); ANG.update(v)
    R0=RECLINE; RECLINE=0.0
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    RECLINE=R0
    ANG.clear(); ANG.update(saved)
    a=math.radians(rec); R=Rx(a)
    allp=np.vstack(list(st.values())); c=allp.mean(0)
    st={n:(V_-c)@R.T+c for n,V_ in st.items()}
    b=math.radians(35)
    tq={n: np.stack([V_[:,0]*math.cos(b)+V_[:,1]*math.sin(b), -V_[:,0]*math.sin(b)+V_[:,1]*math.cos(b), V_[:,2]],1) for n,V_ in st.items()}
    tiles.append((name, splat(st,'front',(300,300)), splat(st,'side',(380,300)), splat(tq,'front',(340,300))))
Wt=sum(t.width for t in tiles[0][1:])
S=Image.new('RGB',(Wt,324*len(tiles)),(0,0,0))
for i,(k,*ims) in enumerate(tiles):
    x=0
    for t in ims: S.paste(t,(x,324*i+24)); x+=t.width
    ImageDraw.Draw(S).text((5,324*i+5),k,fill=(255,255,0))
S.save(sys.argv[1])
