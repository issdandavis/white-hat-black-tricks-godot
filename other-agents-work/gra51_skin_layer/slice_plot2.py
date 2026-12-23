import numpy as np, sys
sys.path.insert(0,'.')
from PIL import Image, ImageDraw
from fastlayer import SkinLayer
who,act,fr=sys.argv[1],sys.argv[2],int(sys.argv[3]); cloths=sys.argv[4].split(',')
solved=sys.argv[5] if len(sys.argv)>5 else None
D=np.load(f'data/{who}_anim.npz')
V=D[f'{who.capitalize()}_Body|'+act][fr-1].astype(float); T=D[f'{who.capitalize()}_Body|tris']
L=SkinLayer(V,T)
lab=L.lab[L.inv[T[:,0]]]
def seg_plane(Vv,Tt,axis,val):
    A=Vv[Tt]; d=A[:,:,axis]-val
    segs=[]
    for k,(tri,dd) in enumerate(zip(A,d)):
        pts=[]
        for i in range(3):
            j=(i+1)%3
            if (dd[i]>0)!=(dd[j]>0):
                t=dd[i]/(dd[i]-dd[j]); pts.append(tri[i]+t*(tri[j]-tri[i]))
        if len(pts)==2: segs.append((pts,k))
    return segs
W=600
cols=['black','green','orange','purple','brown']
def panel(axis,val,hax,vax,hr,vr,extra,title):
    im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im)
    def mp(p):
        return ((p[hax]-hr[0])/(hr[1]-hr[0])*W, W-(p[vax]-vr[0])/(vr[1]-vr[0])*W)
    for (p,q),k in seg_plane(V,T,axis,val):
        dr.line([mp(p),mp(q)],fill=cols[lab[k]%len(cols)],width=2)
    for Vv,Tt,col,wd in extra:
        for (p,q),k in seg_plane(Vv,Tt,axis,val):
            dr.line([mp(p),mp(q)],fill=col,width=wd)
    dr.text((5,5),title,fill='black')
    return im
cc=['blue','red','magenta','cyan']
extra=[]
for i,c in enumerate(cloths):
    extra.append((D[c+'|'+act][fr-1].astype(float),D[c+'|tris'],cc[i],2))
if solved:
    S=np.load(solved); extra.append((S['C'].astype(float),S['TC'],'red',1))
lo=V.min(0); hi=V.max(0)
out=Image.new('RGB',(4*W,2*W),'white')
zs=np.linspace(lo[2]+0.02, lo[2]+0.36, 4) if who=='jules' else np.linspace(0.85,1.2,4)
for i,z0 in enumerate(zs):
    out.paste(panel(2,z0,0,1,(lo[0]-0.02,hi[0]+0.02),(lo[1]-0.02,hi[1]+0.02),extra,f'horiz z={z0:.3f} x horiz y vert'),(i*W,0))
xs=np.linspace(-0.2,0.2,4)
for i,x0 in enumerate(xs):
    out.paste(panel(0,x0,1,2,(lo[1]-0.02,hi[1]+0.02),(lo[2]-0.02,lo[2]+0.9),extra,f'x={x0:.2f} y horiz z vert'),(i*W,W))
out.save(f'renders/slice_{who}_{act}_{fr}.png')
print(zs)
