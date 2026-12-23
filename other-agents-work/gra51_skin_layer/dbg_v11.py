import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    SP=Samples(C,TC,3); P=SP.points(C)
    s,CP,fi,N,d=L.signed(P,method='rim')
    ins=s<0
    print(c,'cloth samples',len(P),'inside body',ins.sum(),'depth mm pct',np.percentile(-s[ins]*1000,[50,90,100]).round(2))
    # deepest cloth samples: where
    idx=np.argsort(s)[:5]
    for i in idx: print('   s %.2f'%(s[i]*1000),'pos',P[i].round(3),'bary',SP.bw[i].round(2))
    sv=L.signed(C,method='rim')[0]
    print('   cloth verts inside',int((sv<0).sum()),'min',round(sv.min()*1000,2))
