import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    inv,CW,TW=weld(C,TC)
    SP=Samples(C,TC,3); P=SP.points(C)
    s,CP,fi,N,d=L.signed(P,method='rim')
    od=outward_dirs(P,s,CP,N,N)
    # cloth triangle solid-outward normal
    fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
    cen=C[TC].mean(1)
    wp=winding_batch(cen+1.5e-4*fn,CW,TW)
    nout=fn*np.where(np.abs(wp)>0.5,-1,1)[:,None]
    # is this triangle on the outer wall of the garment? cast ray along nout: if it hits cloth again -> inner wall
    M=None
    ins=s<0
    dn=np.einsum('ij,ij->i',od,nout[SP.ti])
    print(c,'inside samples',ins.sum())
    for lo,hi in [(-1,-0.5),(-0.5,0.5),(0.5,1.01)]:
        m=ins&(dn>=lo)&(dn<hi)
        print('   exit.clothnormal in [%.1f,%.1f): %d'%(lo,hi,m.sum()))
    deep=ins&(s<-0.004)
    print('   deeper than 4mm:',deep.sum(),' exit.normal pct',np.round(np.percentile(dn[deep],[10,50,90]),2))
    # garment outer wall vs inner wall: distance from sample to ... use ray
    # classify wall by checking if moving along +nout from the triangle leaves the garment and never re-enters within 20mm -> outer
