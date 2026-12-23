import sys, os
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
from PIL import Image, ImageDraw
ages=[float(x) for x in os.environ.get('AGES','-0.5,0,0.35,0.75,1.1,1.5,2.5').split(',')]
rows=[]
for a in ages:
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    b=math.radians(35)
    tq={n: np.stack([V_[:,0]*math.cos(b)+V_[:,1]*math.sin(b), -V_[:,0]*math.sin(b)+V_[:,1]*math.cos(b), V_[:,2]],1) for n,V_ in st.items()}
    rows.append((a,[splat(st,'front',(300,420)), splat(st,'side',(420,420)), splat(tq,'front',(380,420))]))
S=Image.new('RGB',(1100,444*len(rows)),(0,0,0))
for i,(a,row) in enumerate(rows):
    x=0
    for t in row: S.paste(t,(x,444*i+24)); x+=t.width
    ImageDraw.Draw(S).text((5,444*i+5),'age %+.2f'%a,fill=(255,255,0))
S.save(os.environ.get('OUTP','offline/cur2.png'))
