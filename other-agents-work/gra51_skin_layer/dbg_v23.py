import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastsolve import outward_dirs
from solve5 import ClosedField
from skinclip import weld
from fastlayer import winding_batch
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TW=weld(C,TC)
SP=Samples(C,TC,3); P=SP.points(C)
s,CP,fi,N,d=L.signed(P,method='rim')
od=outward_dirs(P,s,CP,N,N)
# cloth outer/inner wall: face normals orientation via winding
F=ClosedField(C,TC)
for t in [2234,2235,2239,4698,4699,4788,2245]:
    j=np.where(SP.ti==t)[0]
    print('tri',t,'corners',TC[t],'corner pos mm',np.round(C[TC[t]]*1000,1).tolist())
    for k in j:
        print('   s %7.2f dir %s face %d bary %s pos %s'%(s[k]*1000, od[k].round(2), fi[k], SP.bw[k].round(2), np.round(P[k]*1000,1)))
# which wall: for each cloth triangle, is its normal pointing out of the cloth solid? and is the triangle on the outer garment surface or inner?
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
cen=C[TC].mean(1)
eps=1.5e-4
w_plus=winding_batch(cen+eps*fn,CW,TW); w_minus=winding_batch(cen-eps*fn,CW,TW)
# normal points outward of solid if +eps side is outside
nout=fn*np.where(np.abs(w_plus)>0.5,-1,1)[:,None]
# outer garment wall: going further along nout leaves garment; inner wall: nout points into the body cavity? Use body distance along normal
for t in [2234,2235,2239,4698,4699,4788,2245]:
    print('tri',t,'solid-outward normal',nout[t].round(2), 'w+ %.2f w- %.2f'%(w_plus[t],w_minus[t]))
