import numpy as np, sys
sys.path.insert(0,'.')
from PIL import Image, ImageDraw
from solve5 import ClosedField
from fastlayer import SkinLayer
who,act,fr=sys.argv[1],sys.argv[2],int(sys.argv[3]); cloths=sys.argv[4].split(',')
solved=sys.argv[5] if len(sys.argv)>5 and sys.argv[5]!='-' else None
D=np.load(f'data/{who}_anim.npz'); fi=fr-1
V=D[f'{who.capitalize()}_Body|'+act][fi].astype(float); T=D[f'{who.capitalize()}_Body|tris']
L=SkinLayer(V,T); vl=L.lab[L.inv]; lab=L.lab[L.inv[T[:,0]]]
# pick hand vertex deepest inside any cloth
best=None
for c in cloths:
    C=D[c+'|'+act][fi].astype(float); TC=D[c+'|tris']
    s=ClosedField(C,TC).signed(V)[0]
    i=int(np.argmin(s))
    if best is None or s[i]<best[0]: best=(s[i],i,c)
ctr=V[best[1]]; print('deepest hand vert',best, ctr.round(4))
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
W=800; R=0.05
cols=['black','green','orange','purple','brown']
cc={'a':'blue','b':'cyan'}
def panel(axis,val,hax,vax,title):
    im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im)
    def mp(p): return ((p[hax]-ctr[hax]+R)/(2*R)*W, W-(p[vax]-ctr[vax]+R)/(2*R)*W)
    for (p,q),k in seg_plane(V,T,axis,val): dr.line([mp(p),mp(q)],fill=cols[lab[k]%5],width=2)
    if solved:
        S=np.load(solved); dr_V=S['V']
        for (p,q),k in seg_plane(dr_V,T,axis,val): dr.line([mp(p),mp(q)],fill='red',width=1)
    for j,c in enumerate(cloths):
        C=D[c+'|'+act][fi].astype(float); TC=D[c+'|tris']
        for (p,q),k in seg_plane(C,TC,axis,val): dr.line([mp(p),mp(q)],fill=['blue','magenta','brown'][j],width=2)
        if solved and c+'_C' in S.files:
            for (p,q),k in seg_plane(S[c+'_C'],TC,axis,val): dr.line([mp(p),mp(q)],fill='red',width=1)
    # 10 mm scale bar
    dr.line([(10,W-10),(10+0.01/(2*R)*W,W-10)],fill='black',width=3)
    dr.text((5,5),title+' (bar=10mm) blue/magenta=cloth, black/green/orange=body, red=after',fill='black'); return im
out=Image.new('RGB',(3*W,W),'white')
out.paste(panel(2,ctr[2],0,1,'horiz z'),(0,0))
out.paste(panel(0,ctr[0],1,2,'slice x'),(W,0))
out.paste(panel(1,ctr[1],0,2,'slice y'),(2*W,0))
out.save(f'renders/zoom_{who}_{act}_{fr}{"" if not solved else "_solved"}.png')
