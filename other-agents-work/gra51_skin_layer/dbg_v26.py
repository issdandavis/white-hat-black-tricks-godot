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
lab=L.lab
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    inv,CW,TWc=weld(C,TC)
    FC=ClosedField(C,TC)
    # body vertices inside cloth
    sb=FC.signed(V)[0]
    inb=sb<0
    print(c,'body verts inside cloth',inb.sum(),'deepest',-sb.min()*1000)
    comp=L.lab[invB]
    for k in np.unique(comp[inb]):
        m=inb&(comp==k)
        print('   comp',k,'count',m.sum(),'deepest',-sb[m].min()*1000)
    # hand vertices inside cloth: cluster them
    pts=V[inb]
    if len(pts):
        print('   bbox of body verts inside cloth mm',np.round(pts.min(0)*1000,1),np.round(pts.max(0)*1000,1))
    # cloth samples inside body
    SP=Samples(C,TC,3); P=SP.points(C)
    s,CP,fi,N,d=L.signed(P,method='rim')
    ins=s<0
    print('   cloth samples inside body',ins.sum(),'bbox mm',np.round(P[ins].min(0)*1000,1),np.round(P[ins].max(0)*1000,1))
    # for the hand components, find extreme vertex of the hand along principal direction (fingertip candidates)
    for k in [0,2]:
        hv=VW[lab==k]
        print('   hand comp',k,'verts',len(hv),'bbox mm',np.round(hv.min(0)*1000,1),np.round(hv.max(0)*1000,1))
