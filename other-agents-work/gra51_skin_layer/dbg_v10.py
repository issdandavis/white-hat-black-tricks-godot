import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from skinclip import weld
from dbg_sides import outer_faces
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); lab=L.lab[L.inv[T[:,0]]]
SP=Samples(V,T,2)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    F=ClosedField(C,TC)
    o,fn,fc=outer_faces(C,TC)
    P=SP.points(V); s,CP,dv=F.signed(P)
    d,CP2,fi,reg=F.mesh.closest(P)
    ins=s<0
    print(c,'samples inside',ins.sum(),' closest face outer',int(o[fi[ins]].sum()),'inner/side',int((~o[fi[ins]]).sum()))
    # per triangle: are inside samples of one hand triangle closest to different walls?
    tri_mixed=0; tri_tot=0
    for t in np.unique(SP.ti[ins]):
        m=(SP.ti==t)&ins
        tri_tot+=1
        if o[fi[m]].any() and (~o[fi[m]]).any(): tri_mixed+=1
    print('   tris with inside samples',tri_tot,'mixed walls',tri_mixed)
    # for inside samples closest to inner wall: depth
    mi=ins&~o[fi]
    if mi.any(): print('   inner-wall samples depth mm pct',np.percentile(-s[mi]*1000,[0,50,100]).round(2))
    mo=ins&o[fi]
    print('   outer-wall samples depth mm pct',np.percentile(-s[mo]*1000,[0,50,100]).round(2))
    # which body component
    print('   inside samples by body comp', {int(k):int((lab[SP.ti[ins]]==k).sum()) for k in np.unique(lab)})
    # direction of inner-wall samples vs outer normal: compare dv with face normal
    dn=np.einsum('ij,ij->i',dv,fn[fi])
    print('   inside samples: dv along closest face normal >0:',int((dn[ins]>0).sum()),'<0',int((dn[ins]<0).sum()))
