import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load('data/snapcopy_v13_b.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
LC=SkinLayer(*weld(C0,TC)[::-1][:0] or (None,None)) if False else None
inv,CW,TW=weld(C0,TC); LCc=SkinLayer(CW,TW)
SP=Samples(C1,TC,3)
for t in [10592,6993,2540,2832]:
    j=np.where(SP.ti==t)[0]
    P0=SP.points(C0)[j]; P1=SP.points(C1)[j]
    s0,CP0,fi0,N0,_=L.signed(P0,method='rim'); s1,CP1,fi1,N1,_=L.signed(P1,method='rim')
    k=np.argmin(s1)
    ex=CP1[k]-P1[k]; ex/=np.linalg.norm(ex)
    # shell outward normal at sample: use garment signed
    print('tri',t,'verts',np.round(C1[TC[t]],3).tolist())
    for q in np.argsort(s1)[:4]:
        e=CP1[q]-P1[q]; e=e/max(np.linalg.norm(e),1e-12)
        print('   s0 %.2f s1 %.2f exit_now'%(s0[q]*1000,s1[q]*1000),np.round(e,2),'move',np.round((P1[q]-P0[q])*1000,1),'bodycomp',L.lab[fi1[q]], 'closest',CP1[q].round(3))
    # corners signed
    sc=L.signed(C1[TC[t]],method='rim')[0]; sc0=L.signed(C0[TC[t]],method='rim')[0]
    print('   corners s0',np.round(sc0*1000,1),'s1',np.round(sc*1000,1),'corner moves',np.round((C1[TC[t]]-C0[TC[t]])*1000,1).tolist())
    # garment side of closest body point
    print('   garment signed of closest body pt mm', np.round(LCc.signed(CP1,method='rim')[0]*1000,1))
