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
SP=Samples(C,TC,3); P=SP.points(C)
s,CP,fi,N,d=L.signed(P,method='rim')
od=outward_dirs(P,s,CP,N,N)
# garment outward normal at cloth sample: from closest cloth point
# use triangle normal of sample's triangle, oriented outward of cloth solid
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
cen=C[TC].mean(1)
wp=winding_batch(cen+1.5e-4*fn,CW,TWc)
nout=(fn*np.where(np.abs(wp)>0.5,-1,1)[:,None])[SP.ti]
labf=L.lab[L.inv[T[fi,0]]]
inside=s< -0.003
# hand vertices inside this cloth, per hand
sb=FC.signed(V)[0]
for k in [0,2]:
    hv=np.where((sb<0)&(L.lab[invB]==k))[0]
    if len(hv)==0: continue
    m=inside&(labf==k)
    print(c,'hand',k,'hand verts inside cloth',len(hv),'cloth samples inside hand deeper 3mm',m.sum())
    if m.sum()==0: continue
    H=V[hv]
    # PCA of hand verts inside cloth
    cc=H.mean(0); u,sv,vt=np.linalg.svd(H-cc,full_matrices=False)
    ax=vt[0]
    pr=(H-cc)@ax
    print('   PCA axis',ax.round(2),'range mm',np.round([pr.min()*1000,pr.max()*1000],1),'sv',sv.round(4))
    # which end is the tip? tip = end farther from ... look at both ends: count? print both end positions
    e1=H[np.argmin(pr)]; e2=H[np.argmax(pr)]
    print('   end1 mm',np.round(e1*1000,1),'end2 mm',np.round(e2*1000,1))
    # cloth samples: projection on axis
    pc=(P[m]-cc)@ax
    print('   cloth inside samples proj pct mm',np.round(np.percentile(pc,[0,50,100])*1000,1))
    # direction of cloth normal relative to axis
    dn=nout[m]@ax
    print('   cloth normal . axis pct',np.round(np.percentile(dn,[10,50,90]),2))
    # exit dir . axis
    de=od[m]@ax
    print('   exit dir . axis pct',np.round(np.percentile(de,[10,50,90]),2))
    # is the cloth inside-hand part near one end? 
    # distance from cloth samples to hand surface along +-axis: how far to leave the hand along axis
    ts=np.arange(0,0.08,0.0005)
    for sgn,nm in [(1,'+ax'),(-1,'-ax')]:
        Q=(P[m][:,None,:]+ts[None,:,None]*sgn*ax[None,None,:]).reshape(-1,3)
        sq=L.signed(Q,method='rim')[0].reshape(m.sum(),len(ts))
        out=[]
        for a in range(m.sum()):
            kk=np.where(sq[a]>=0)[0]
            out.append(ts[kk[0]] if len(kk) else np.nan)
        out=np.array(out)
        print('   leave hand along',nm,'mm pct',np.round(np.nanpercentile(out*1000,[10,50,90]),1),'no exit',np.isnan(out).sum())
