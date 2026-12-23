import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
from solve5 import ClosedField
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
c=sys.argv[1]
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TWc=weld(C,TC)
FC=ClosedField(C,TC)
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
cen=C[TC].mean(1)
wp=winding_batch(cen+1.5e-4*fn,CW,TWc)
nout=fn*np.where(np.abs(wp)>0.5,-1,1)[:,None]
# wall classification: from centroid go along +nout; if it hits cloth again within 8 mm -> inner wall (the other wall is outside)
M=FC.mesh
ts=np.arange(0.0004,0.008,0.0004)
Q=(cen[:,None,:]+ts[None,:,None]*nout[:,None,:]).reshape(-1,3)
# winding in cloth
w=winding_batch(Q,CW,TWc).reshape(len(cen),len(ts))
# leaving solid: first outside then re-enter?
outside=np.abs(w)<0.5
reenter=np.zeros(len(cen),bool)
for a in range(len(cen)):
    o=outside[a]
    if o.any():
        k=np.argmax(o)
        if (~o[k:]).any(): reenter[a]=True
inner=reenter
print(c,'tris',len(TC),'inner wall tris',inner.sum(),'outer',(~inner).sum())
# hand vertices inside cloth: are they beyond the inner wall? check winding of hand verts in cloth, and their distance to torso
sb=FC.signed(V)[0]
comp=L.lab[invB]
for k in [0,2]:
    hv=np.where((sb<0)&(comp==k))[0]
    if len(hv)==0: continue
    print(' hand',k,'verts inside cloth',len(hv),'depth mm',np.round(-sb[hv]*1000,2).max())
# For cloth samples inside hand: does the hand extend through the cloth to the inner side?
SP=Samples(C,TC,3); P=SP.points(C)
s,CP,fi,N,d=L.signed(P,method='rim')
labf=L.lab[L.inv[T[fi,0]]]
# sample wall
sw=inner[SP.ti]
ins=s<0
print(' cloth samples inside body',ins.sum(),'on inner-wall tris',(ins&sw).sum(),'on outer-wall tris',(ins&~sw).sum())
# signed distance of cloth vertices to torso? use body signed: cloth samples s
# distance from cloth outer surface to body: for outer wall samples, s to body
for wall,nm in [(False,'outer wall'),(True,'inner wall')]:
    m=sw==wall
    print('  ',nm,'samples',m.sum(),'s to body pct mm',np.round(np.percentile(s[m],[1,5,25,50])*1000,2))
