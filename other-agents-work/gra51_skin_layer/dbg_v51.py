import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load('data/dbg_v49.npz'); C=Z['C']; C1=Z['C1']; TC=Z['TC']
SP=Samples(C,TC,3)
P0=SP.points(C); s0=L.signed(P0,method='rim')[0]
P1=SP.points(C1); s1=L.signed(P1,method='rim')[0]
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
i=np.argmin(s0); t=SP.ti[i]
print('deepest tri',t,'s',s0[i]*1000,'->',s1[i]*1000)
print('corner moves mm',np.round((C1[TC[t]]-C[TC[t]])*1000,3).tolist())
if t in out:
    print('dbg44 min translation',out[t]['dmin']*1000, np.round(out[t]['all'][0][1],2))
# deepest triangles: for triangles with deep samples, movement of corners
for t in np.unique(SP.ti[s0<-0.008]):
    j=np.where(SP.ti==t)[0]
    mv=(C1[TC[t]]-C[TC[t]])*1000
    b=out.get(int(t))
    print('tri',t,'min s %.2f -> %.2f'%(s0[j].min()*1000,s1[j].min()*1000),'corner move',np.round(np.linalg.norm(mv,axis=1),2),'target',None if b is None else (round(b['dmin']*1000,1), np.round(b['all'][0][1],2)), 'move vec', np.round(mv.mean(0),2))
