import numpy as np, sys
from PIL import Image, ImageDraw
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C0=D['Jules_Jeans|idle'][54].astype(float); TC=D['Jules_Jeans|tris']
C3=np.load('data/solved_v3dbg_jules_idle_55_Jules_Jeans.npz')['C']
def seg_plane(Vv,Tt,axis,val):
    A=Vv[Tt]; d=A[:,:,axis]-val
    segs=[]
    for tri,dd in zip(A,d):
        pts=[]
        for i in range(3):
            j=(i+1)%3
            if (dd[i]>0)!=(dd[j]>0):
                t=dd[i]/(dd[i]-dd[j]); pts.append(tri[i]+t*(tri[j]-tri[i]))
        if len(pts)==2: segs.append(pts)
    return segs
W=600
def panel(axis,val,hax,vax,hr,vr,lines,title):
    im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im)
    def mp(p):
        return ((p[hax]-hr[0])/(hr[1]-hr[0])*W, W-(p[vax]-vr[0])/(vr[1]-vr[0])*W)
    for Vv,Tt,col,wd in lines:
        for p,q in seg_plane(Vv,Tt,axis,val):
            dr.line([mp(p),mp(q)],fill=col,width=wd)
    dr.text((5,5),title,fill='black')
    return im
out=Image.new('RGB',(3*W,2*W),'white')
for col,x0 in enumerate([-0.16,-0.15,-0.14]):
  for row,(C,nm) in enumerate([(C0,'before'),(C3,'after solve3')]):
    im=panel(0,x0,1,2,(-0.08,0.10),(0.86,1.06),[(V,T,'black',2),(C,TC,'blue',2)],f'{nm} x={x0} horiz=y vert=z')
    out.paste(im,(col*W,row*W))
out.save('renders/slice_jeans_x.png')
out=Image.new('RGB',(3*W,W),'white')
for col,z0 in enumerate([0.95,0.97,0.99]):
    im=panel(2,z0,0,1,(-0.26,0.12),(-0.12,0.12),[(V,T,'black',2),(C0,TC,'blue',2),(C3,TC,'red',1)],f'z={z0} black body blue before red after')
    out.paste(im,(col*W,0))
out.save('renders/slice_jeans_z.png')
