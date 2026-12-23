import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastsolve import outward_dirs
from skinclip import weld
Z=np.load('data/dbg_v16.npz'); C0=Z['C0']; C=Z['C']; TC=Z['TC']
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
SP=Samples(C0,TC,3)
P0=SP.points(C0); s0=L.signed(P0,method='rim')[0]
P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
od0=outward_dirs(P0,s0,L.signed(P0,method='rim')[1],L.signed(P0,method='rim')[3],L.signed(P0,method='rim')[3])
i=np.argmin(s0)
print('deepest before sample',i,'tri',SP.ti[i],'s0',s0[i]*1000,'s after',s[i]*1000,'pos',P0[i])
print('exit dir before',od0[i])
mv=(P[i]-P0[i]); print('move mm',mv*1000, 'along exit', mv@od0[i]*1000)
# body component of closest face
lab=L.lab[L.inv[T[fi,0]]]
ins=s<0
print('after: inside samples',ins.sum(),'by closest comp',{int(k):int((lab[ins]==k).sum()) for k in np.unique(lab[ins])})
# hand geometry around deepest point: cast rays from P0[i] along +-exit dir and find hand surface crossings
from fastgeom import TriMesh
# thickness of hand: sample along line
dirn=od0[i]
line=P0[i][None,:]+np.linspace(-0.03,0.03,121)[:,None]*dirn[None,:]
sl,_,_,_,_=L.signed(line,method='rim')
print('signed dist along exit line (t mm, s mm):')
for t,sv in zip(np.linspace(-30,30,121),sl*1000):
    pass
prof=''.join('+' if sv>0 else '-' for sv in sl)
print(prof, ' (-=inside body, from t=-30 to +30 mm along exit dir)')
print(np.round(sl*1000,1).tolist())
# also: distance from deepest sample to body surface other side: check cloth thickness near it
inv,CW,TW=weld(C0,TC)
