# offline three-quarter (yaw 35, from above) preview using the same camera basis idea as Blender track_quat('-Z','Y')
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
SRC=open('baby_growth.py').read()
def cam_basis(yaw, el, up='Y'):
    d = np.array([math.sin(yaw)*math.cos(el), -math.cos(yaw)*math.cos(el), math.sin(el)])  # camera position direction
    f = -d  # forward
    u = np.array([0,1.0,0]) if up=='Y' else np.array([0,0,1.0])
    r = np.cross(f, u); r/=np.linalg.norm(r)
    uu = np.cross(r, f)
    return r, uu
def splat_cam(stage, yaw, el, size=(420,640), up='Y', n=5):
    W,Hh=size
    allp=np.vstack([dense(nm, stage[nm], n) for nm in stage])
    r,uu=cam_basis(yaw, el, up)
    fwd=-np.array([math.sin(yaw)*math.cos(el), -math.cos(yaw)*math.cos(el), math.sin(el)])
    u=allp@r; v=allp@uu; dd=allp@fwd
    cu=0.5*(u.min()+u.max()); span=max(v.max()-v.min(),(u.max()-u.min())*Hh/W)*1.10
    v0=0.5*(v.min()+v.max())-0.5*span; sc=Hh/span
    x=(W/2+(u-cu)*sc).astype(int); y=(Hh-1-(v-v0)*sc).astype(int)
    dn=(dd-dd.min())/(np.ptp(dd)+1e-9)
    zb=np.full((Hh,W),-1e9); ok=(x>=0)&(x<W)&(y>=0)&(y<Hh)
    np.maximum.at(zb,(y[ok],x[ok]),dn[ok]); m=zb>-1e8
    A=np.zeros((Hh,W,3),np.uint8); A[:]=(60,64,72); A[m]=(220,210,190)
    return Image.fromarray(A)
ages=[float(a) for a in os.environ.get('AGES','-0.5,0,0.75').split(',')]
tiles=[]
for a in ages:
    exec(SRC)
    for k,v in json.loads(os.environ.get('ANGSET','{}')).items(): ANG[k]=v
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    rr=recline_amount(a); el=math.radians(90*rr)
    tiles.append(splat_cam(st,0,el))
    tiles.append(splat_cam(st,math.radians(35),el))
    tiles.append(splat_cam(st,math.radians(35),el,up='Z'))
S=Image.new('RGB',(sum(t.width for t in tiles),tiles[0].height)); x=0
for t in tiles: S.paste(t,(x,0)); x+=t.width
S.save(os.environ.get('OUTP','offline/tq_preview.png'))
