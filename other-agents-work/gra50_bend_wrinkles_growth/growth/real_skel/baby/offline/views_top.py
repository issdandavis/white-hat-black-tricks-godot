import sys, os, json
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
from PIL import Image, ImageDraw
SRC=open('baby_growth.py').read()
ages=[float(x) for x in os.environ.get('AGES','-0.5,0').split(',')]
ov=json.loads(os.environ.get('OV','{}'))
def rot(st,R):
    return {n: V_@R.T for n,V_ in st.items()}
tiles=[]
for a in ages:
    exec(SRC)
    for k,v in ov.items():
        if k in ANG: ANG[k]=v
        elif k in ANG_CRAWL: ANG_CRAWL[k]=v
        elif k in ANG_UPRIGHT: ANG_UPRIGHT[k]=v
        else: globals()[k]=v
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    row=[splat(st,'side',(420,420))]
    # camera above, tilted toward the feet by e degrees from vertical: rotate about X by -(90-e)?? build views
    for e in [float(x) for x in os.environ.get('ELEVS','90,60,45').split(',')]:
        # looking down from above, tilted: rotate model about X so that the viewing direction from -Y? simpler: rotate about X by e-90 then front view
        R=Rx(math.radians(e-90.0))
        row.append(splat(rot(st,R),'front',(420,420)))
    b=math.radians(35); R=Rz(0)
    tiles.append((a,row))
W=sum(t.width for t in tiles[0][1]); Hh=440*len(tiles)
S=Image.new('RGB',(W,Hh),(0,0,0))
for i,(a,row) in enumerate(tiles):
    x=0
    for t in row: S.paste(t,(x,440*i+20)); x+=t.width
    ImageDraw.Draw(S).text((5,440*i+4),'age %+.2f side | top views'%a,fill=(255,255,0))
S.save(os.environ.get('OUTP','offline/views_top.png'))
