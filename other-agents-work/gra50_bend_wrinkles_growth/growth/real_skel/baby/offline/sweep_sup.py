import sys, os, json
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
from PIL import Image, ImageDraw
age=float(os.environ.get('AGE','-0.5'))
variants=json.loads(os.environ['VARS'])
tiles=[]
SRC=open(os.environ.get('BG','baby_growth.py')).read()
for v in variants:
    exec(SRC)
    for k,val in v.items():
        D={'ANG':ANG,'CRAWL':ANG_CRAWL,'UP':ANG_UPRIGHT}[os.environ.get('TGT','ANG')]
        if k in D: D[k]=val
        else: globals()[k]=val
    st,s_,H=stage_np(N,age); morph_skull(st,age); pose_baby(st,age)
    b=math.radians(35)
    tq={n: np.stack([V_[:,0]*math.cos(b)+V_[:,1]*math.sin(b), -V_[:,0]*math.sin(b)+V_[:,1]*math.cos(b), V_[:,2]],1) for n,V_ in st.items()}
    top={n: np.stack([V_[:,0], -V_[:,2], -V_[:,1]],1) for n,V_ in st.items()}  # from above: front view shows x vs -y
    tiles.append((v,[splat(st,'side',(380,380)), splat(tq,'front',(380,380)), splat(top,'front',(380,380))]))
cols=2
rows=(len(tiles)+cols-1)//cols
S=Image.new('RGB',(cols*1140,rows*400),(0,0,0))
for i,(v,row) in enumerate(tiles):
    x0=(i%cols)*1140; y0=(i//cols)*400
    x=x0
    for t in row: S.paste(t,(x,y0+20)); x+=t.width
    ImageDraw.Draw(S).text((x0+5,y0+4),'%d %s'%(i,json.dumps(v)),fill=(255,255,0))
S.save(os.environ.get('OUTP','offline/sweep_sup.png'))
