import sys, os
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
from PIL import Image
tiles=[]
for a in [-0.5,0.0,0.75,1.5]:
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    b=math.radians(35)
    tq={n: np.stack([V_[:,0]*math.cos(b)+V_[:,1]*math.sin(b), -V_[:,0]*math.sin(b)+V_[:,1]*math.cos(b), V_[:,2]],1) for n,V_ in st.items()}
    tiles.append([splat(st,'front',(300,520)), splat(st,'side',(300,520)), splat(tq,'front',(300,520))])
S=Image.new('RGB',(900,520*4),(0,0,0))
for i,row in enumerate(tiles):
    for j,t in enumerate(row): S.paste(t,(300*j,520*i))
S.save('offline/cur_now.png')
