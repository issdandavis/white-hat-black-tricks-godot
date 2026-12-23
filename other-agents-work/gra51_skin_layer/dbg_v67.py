import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
c='Jules_Hoodie'
C0=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TW=weld(C0,TC)
LC=SkinLayer(CW,TW)
SP=Samples(C0,TC,4)
P=SP.points(C0); s,CP,fi,N,d=L.signed(P,method='rim')
deep=np.where(s<-0.006)[0]
print('deep samples',len(deep))
# side of garment: signed distance of sample wrt cloth is 0 (on surface). Use the body closest point CP: is CP inside garment?
sc=LC.signed(CP[deep],method='rim')[0]
print('closest-body-point of deep samples: inside garment solid',(sc<0).sum(),'outside',(sc>=0).sum())
# classify deep samples by which side of the cloth they belong: outer vs inner surface.
# compute cloth normals at samples
fn=np.cross(C0[TC[:,1]]-C0[TC[:,0]],C0[TC[:,2]]-C0[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-15
# orientation: +fn points out of shell? verified earlier +NW points to outside world for outer surface. For inner surface +NW points into the garment interior? 
# Determine side by stepping along normal both ways and testing garment signed distance? simpler: step small eps along +fn and -fn, see which is outside the cloth solid.
n=fn[SP.ti[deep]]
e=0.0015
sp=LC.signed(P[deep]+e*n,method='rim')[0]; sm=LC.signed(P[deep]-e*n,method='rim')[0]
outer = sp>sm  # +n goes outside solid
print('deep samples on side where +normal exits solid:',outer.sum(),'other:',(~outer).sum())
# outward normal of shell at sample
on=np.where(outer[:,None],n,-n)
# direction from sample to body closest point
ex=CP[deep]-P[deep]; ex/=np.linalg.norm(ex,axis=1,keepdims=True)+1e-15
dot=np.einsum('ij,ij->i',ex,on)
print('exit dir dot shell-outward-normal: pct',np.percentile(dot,[5,25,50,75,95]).round(2))
# where is the body closest point relative to garment
print('garment signed dist of body closest pts mm pct',np.percentile(sc*1000,[5,25,50,75,95]).round(1))
