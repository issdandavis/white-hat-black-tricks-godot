import numpy as np, sys
sys.path.insert(0,'.')
from PIL import Image, ImageDraw
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
who,act,fr,cl=sys.argv[1:5]; fr=int(fr)
solved = sys.argv[5] if len(sys.argv)>5 else None
D=np.load(f'data/{who}_anim.npz'); fi=fr-1
V=D[f'{who.capitalize()}_Body|'+act][fi].astype(float); T=D[f'{who.capitalize()}_Body|tris']
L=SkinLayer(V,T); lab=L.lab[L.inv[T[:,0]]]
C0=D[cl+'|'+act][fi].astype(float); TC=D[cl+'|tris']
a,b=overlap_pairs(TriMesh(V,T),TriMesh(C0,TC))
P=V[T[a]].reshape(-1,3)
side=sys.argv[7] if len(sys.argv)>7 else 'L'
P=P[P[:,0]<0] if side=='L' else P[P[:,0]>0]
ctr=P.mean(0); print('overlap centroid',ctr.round(3),'extent',P.min(0).round(3),P.max(0).round(3))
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
cols=['black','green','orange','purple','brown']
W=700; R=0.16
def panel(axis,val,hax,vax,extra,title):
    im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im)
    hr=(ctr[hax]-R/2,ctr[hax]+R/2); vr=(ctr[vax]-R/2,ctr[vax]+R/2)
    def mp(p): return ((p[hax]-hr[0])/(2*R)*W, W-(p[vax]-vr[0])/(2*R)*W)
    for (p,q),k in seg_plane(V,T,axis,val): dr.line([mp(p),mp(q)],fill=cols[lab[k]%5],width=2)
    for Vv,Tt,col,wd in extra: 
        for (p,q),k in seg_plane(Vv,Tt,axis,val): dr.line([mp(p),mp(q)],fill=col,width=wd)
    dr.text((5,5),title,fill='black'); return im
extra=[(C0,TC,'blue',2)]
if solved:
    S=np.load(solved); extra.append((S['C'].astype(float),S['TC'],'red',1))
# other cloths
for oc in sys.argv[6].split(',') if len(sys.argv)>6 and sys.argv[6] else []:
    extra.append((D[oc+'|'+act][fi].astype(float),D[oc+'|tris'],'gray',1))
out=Image.new('RGB',(3*W,W),'white')
out.paste(panel(2,ctr[2],0,1,extra,'horiz slice z, x-> y^'),(0,0))
out.paste(panel(0,ctr[0],1,2,extra,'slice x, y-> z^'),(W,0))
out.paste(panel(1,ctr[1],0,2,extra,'slice y, x-> z^'),(2*W,0))
out.save(f'renders/hand_slice_{who}_{act}_{fr}_{cl}_{side}z.png')
