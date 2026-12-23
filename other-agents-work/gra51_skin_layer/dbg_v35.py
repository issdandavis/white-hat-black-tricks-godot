import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
from solve5 import ClosedField
from scipy.spatial import cKDTree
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
SP=Samples(C,TC,3); P=SP.points(C)
s,CP,fi,N,d=L.signed(P,method='rim')
od=outward_dirs(P,s,CP,N,N)
labf=L.lab[L.inv[T[fi,0]]]
ns=nout[SP.ti]
# hand verts
sb,CPb,_=FC.signed(V)
comp=L.lab[invB]
for k in [0,2]:
    m=np.where((s<0)&(labf==k))[0]
    if len(m)==0: continue
    hv=np.where(comp==k)[0]
    H=V[hv]
    tree=cKDTree(H)
    # for each inside cloth sample, find hand vertices near it; estimate inward direction: direction from sample to the hand part that is inside the garment
    # hand vertices inside garment: those on the inner side of cloth. Use: hand vertex is 'inside garment' if it is on the inner side of the cloth and close to cloth
    dd,cp,cfi,reg=FC.mesh.closest(H)
    # side: (H - cp) . nout
    side=np.einsum('ij,ij->i',H-cp,nout[cfi])
    inner=side< -0.0015  # beyond inner wall (shell ~3mm)
    outer=side>0.0015
    print(c,'hand',k,'hand verts',len(hv),'inside shell',(sb[hv]<0).sum(),'inner side of garment',inner.sum(),'outer side',outer.sum())
    if inner.sum():
        print('   inner-side hand verts: dist to cloth mm pct',np.round(np.percentile(dd[inner],[10,50,90,100])*1000,1), 'bbox', np.round(H[inner].min(0)*1000,1),np.round(H[inner].max(0)*1000,1))
    # for inside cloth samples, direction to nearest inner-side hand vertex
    if inner.sum():
        ti=cKDTree(H[inner])
        dI,jI=ti.query(P[m])
        dirI=H[inner][jI]-P[m]; dirI/=np.linalg.norm(dirI,axis=1,keepdims=True)
        print('   inside samples',len(m),'dist to nearest inner-side hand vert mm pct',np.round(np.percentile(dI,[10,50,90])*1000,1))
        print('   dir-to-inner . cloth outward normal pct',np.round(np.percentile(np.einsum('ij,ij->i',dirI,ns[m]),[10,50,90]),2))
        print('   dir-to-inner . exit dir pct',np.round(np.percentile(np.einsum('ij,ij->i',dirI,od[m]),[10,50,90]),2))
        print('   exit dir . cloth outward normal pct',np.round(np.percentile(np.einsum('ij,ij->i',od[m],ns[m]),[10,50,90]),2))
