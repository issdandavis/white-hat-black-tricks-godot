import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load(sys.argv[1]); C=Z['Jules_Hoodie_C0']; C1=Z['Jules_Hoodie_C']; TC=Z['Jules_Hoodie_TC']
SP=Samples(C,TC,3)
P0=SP.points(C); s0=L.signed(P0,method='rim')[0]
P1=SP.points(C1); s1=L.signed(P1,method='rim')[0]
print('deepest before',-s0.min()*1000,'after',-s1.min()*1000,'inside',(s0<0).sum(),(s1<0).sum())
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
for t in np.unique(SP.ti[s0<-0.008]):
    j=np.where(SP.ti==t)[0]
    mv=(C1[TC[t]]-C[TC[t]])*1000
    print('tri',t,'s %.2f -> %.2f'%(s0[j].min()*1000,s1[j].min()*1000),'corner mv',np.round(mv,2).tolist())
