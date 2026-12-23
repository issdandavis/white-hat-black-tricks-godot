import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from solve2 import Samples
from fastlayer import SkinLayer
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
FB=ClosedField(VW,TW)  # not closed (open rims) - use layer sign instead
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    SPc=Samples(C,TC,3); Pc=SPc.points(C)
    sc=L.signed(Pc,method='rim')[0]
    Fc=ClosedField(C,TC)
    SPb=Samples(V,T,2); Pb=SPb.points(V)
    sb=Fc.signed(Pb)[0]
    for t in np.unique(SPc.ti[sc<0]):
        m=SPc.ti==t
        ins=m&(sc<0)
        if ins.sum()==0: continue
    # hand triangles that have samples inside cloth: for samples inside cloth, is the sample inside the hand volume?
    from fastlayer import winding_batch
    lab=L.lab
    comps={}
    for cc in np.unique(lab):
        comps[int(cc)]=TW[lab[TW[:,0]]==cc]
    inside_hand=np.zeros(len(Pc),bool)
    for cc,tc in comps.items():
        if len(tc)<1000 or len(tc)>5000: continue
        w=winding_batch(Pc,VW,tc)
        inside_hand |= np.abs(w)>0.5
    print(c,'cloth samples inside body',int((sc<0).sum()),'of which inside a hand volume',int(((sc<0)&inside_hand).sum()))
    # body samples inside cloth: are they inside hand volume? trivially yes if on hand
    # For cloth samples inside hand: distance to hand surface = -sc if inside
    # Check hand samples inside cloth vs cloth samples inside hand: count hand triangles crossing
    tri_hand=np.unique(SPb.ti[sb<0])
    print('   body tris with samples inside cloth',len(tri_hand))
    # For each such body triangle, does it have samples on both sides? measure
