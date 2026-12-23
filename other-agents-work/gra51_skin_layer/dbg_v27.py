import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
from solve5 import ClosedField
from PIL import Image, ImageDraw
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
lab=L.lab
# hand comp 0 verts
for k in [0,2]:
    hv=VW[lab==k]
    # PCA
    c=hv.mean(0); u,sv,vt=np.linalg.svd(hv-c,full_matrices=False)
    print('hand',k,'center',c.round(3),'pca axes',vt.round(2).tolist(),'sv',sv.round(3))
    for ax in range(3):
        pr=(hv-c)@vt[ax]
        print('   axis',ax,'range mm',np.round([pr.min()*1000,pr.max()*1000],1))
# plot 3 views of whole lower body around hips, wide
ctr=np.array([-0.06,-0.05,0.97])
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
labf=L.lab[L.inv[T[:,0]]]
W=700;R=0.25
cols={0:'orange',1:'black',2:'purple'}
def panel(axis,val,hax,vax,title):
    im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im)
    def mp(p): return ((p[hax]-ctr[hax]+R)/(2*R)*W, W-(p[vax]-ctr[vax]+R)/(2*R)*W)
    for (p,q),k in seg_plane(V,T,axis,val): dr.line([mp(p),mp(q)],fill=cols.get(int(labf[k]),'gray'),width=2)
    for j,c in enumerate(['Jules_Hoodie','Jules_Jeans']):
        C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
        for (p,q),k in seg_plane(C,TC,axis,val): dr.line([mp(p),mp(q)],fill=['blue','magenta'][j],width=2)
    # mark deepest hoodie sample
    dr.line([(10,W-10),(10+0.05/(2*R)*W,W-10)],fill='black',width=3)
    dr.text((5,5),title+' bar=50mm',fill='black')
    return im
out=Image.new('RGB',(3*W,W),'white')
out.paste(panel(2,0.977,0,1,'horiz z'),(0,0))
out.paste(panel(0,-0.164,1,2,'slice x'),(W,0))
out.paste(panel(1,0.022,0,2,'slice y'),(2*W,0))
out.save('renders/dbg_v27_wide.png')
