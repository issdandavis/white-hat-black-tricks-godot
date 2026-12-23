import numpy as np, sys
sys.path.insert(0,'.')
from PIL import Image, ImageDraw
from fastlayer import SkinLayer
# usage: who act fr cloths axis val hax vax cx cy cz R out [solved]
who,act,fr=sys.argv[1],sys.argv[2],int(sys.argv[3]); cloths=sys.argv[4].split(',')
axis,val,hax,vax=int(sys.argv[5]),float(sys.argv[6]),int(sys.argv[7]),int(sys.argv[8])
ctr=np.array([float(x) for x in sys.argv[9:12]]); R=float(sys.argv[12]); out=sys.argv[13]
solved=sys.argv[14] if len(sys.argv)>14 else None
D=np.load(f'data/{who}_anim.npz'); fi=fr-1
W_=who.capitalize()
V=D[f'{W_}_Body|'+act][fi].astype(float); T=D[f'{W_}_Body|tris']
L=SkinLayer(V,T); lab=L.lab[L.inv[T[:,0]]]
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
W=900
im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im)
def mp(p): return ((p[hax]-ctr[hax]+R)/(2*R)*W, W-(p[vax]-ctr[vax]+R)/(2*R)*W)
cols={0:'orange',1:'black',2:'purple'}
for (p,q),k in seg_plane(V,T,axis,val): dr.line([mp(p),mp(q)],fill=cols.get(int(lab[k]),'gray'),width=2)
S=np.load(solved) if solved else None
for j,c in enumerate(cloths):
    C=D[c+'|'+act][fi].astype(float); TC=D[c+'|tris']
    for (p,q),k in seg_plane(C,TC,axis,val): dr.line([mp(p),mp(q)],fill=['blue','magenta','brown','green'][j],width=2)
    if S is not None and c+'_C' in S.files:
        for (p,q),k in seg_plane(S[c+'_C'],S[c+'_TC'] if c+'_TC' in S.files else TC,axis,val): dr.line([mp(p),mp(q)],fill='red',width=2)
# grid every 10mm
for g in np.arange(-R,R,0.01):
    x=(g+R)/(2*R)*W
    dr.line([(x,0),(x,W)],fill=(235,235,235))
    dr.line([(0,x),(W,x)],fill=(235,235,235))
for (p,q),k in seg_plane(V,T,axis,val): dr.line([mp(p),mp(q)],fill=cols.get(int(lab[k]),'gray'),width=2)
for j,c in enumerate(cloths):
    C=D[c+'|'+act][fi].astype(float); TC=D[c+'|tris']
    for (p,q),k in seg_plane(C,TC,axis,val): dr.line([mp(p),mp(q)],fill=['blue','magenta','brown','green'][j],width=2)
    if S is not None and c+'_C' in S.files:
        for (p,q),k in seg_plane(S[c+'_C'],S[c+'_TC'] if c+'_TC' in S.files else TC,axis,val): dr.line([mp(p),mp(q)],fill='red',width=2)
dr.line([(10,W-10),(10+0.01/(2*R)*W,W-10)],fill='black',width=3)
dr.text((5,5),f'{who} {act} {fr} axis {axis}={val} h={hax} v={vax} grid=10mm; red=after',fill='black')
im.save(out)
