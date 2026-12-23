import numpy as np, sys
sys.path.insert(0,'.')
from PIL import Image, ImageDraw
from solve2 import Samples
from fastlayer import SkinLayer
from skinclip import weld, components_of
from fastgeom import TriMesh
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
lab=L.lab[L.inv[T[:,0]]]
def seg_plane(Vv,Tt,axis,val):
    A=Vv[Tt]; d=A[:,:,axis]-val; segs=[]
    for k,(tri,dd) in enumerate(zip(A,d)):
        pts=[]
        for i in range(3):
            j=(i+1)%3
            if (dd[i]>0)!=(dd[j]>0):
                t=dd[i]/(dd[i]-dd[j]); pts.append(tri[i]+t*(tri[j]-tri[i]))
        if len(pts)==2: segs.append((pts,k))
    return segs
cloths=['Jules_Hoodie','Jules_Jeans']
SP=Samples(D['Jules_Hoodie|idle'][54].astype(float),D['Jules_Hoodie|tris'],3)
P=SP.points(D['Jules_Hoodie|idle'][54].astype(float))
s=L.signed(P,method='rim')[0]
ctr=P[np.argmin(s)]
print('deepest hoodie sample',ctr)
W=700; R=0.045
cols={0:'orange',1:'black',2:'purple'}
def panel(axis,val,hax,vax,title):
    im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im)
    def mp(p): return ((p[hax]-ctr[hax]+R)/(2*R)*W, W-(p[vax]-ctr[vax]+R)/(2*R)*W)
    for (p,q),k in seg_plane(V,T,axis,val): dr.line([mp(p),mp(q)],fill=cols.get(int(lab[k]),'gray'),width=2)
    for j,c in enumerate(cloths):
        C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
        for (p,q),k in seg_plane(C,TC,axis,val): dr.line([mp(p),mp(q)],fill=['blue','magenta'][j],width=2)
    dr.line([(10,W-10),(10+0.01/(2*R)*W,W-10)],fill='black',width=3)
    dr.text((5,5),title+' bar=10mm; blue=hoodie magenta=jeans; orange/purple=hands black=torso',fill='black')
    return im
out=Image.new('RGB',(3*W,W),'white')
out.paste(panel(2,ctr[2],0,1,'horiz z=%.3f'%ctr[2]),(0,0))
out.paste(panel(0,ctr[0],1,2,'slice x=%.3f'%ctr[0]),(W,0))
out.paste(panel(1,ctr[1],0,2,'slice y=%.3f'%ctr[1]),(2*W,0))
out.save('renders/dbg_v24_deepest.png')
