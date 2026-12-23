import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from solve2 import Samples
from fastsolve import adjacency_w
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
body=TriMesh(V,T)
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TW=weld(C,TC); nw=len(CW)
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
SP=Samples(C,TC,3)
base=len(overlap_pairs(body,TriMesh(C,TC))[0])
print('base',base)
# assignment: each vertex takes vector of incident overlapping tri with max dmin
for mode in ['max','avg']:
    vec=np.zeros((nw,3)); best=np.zeros(nw); acc=np.zeros((nw,3)); cnt=np.zeros(nw)
    for t,o in out.items():
        v=np.array(o['all'][0][1])*o['dmin']
        for k in TW[t]:
            if o['dmin']>best[k]: best[k]=o['dmin']; vec[k]=v
            acc[k]+=v; cnt[k]+=1
    if mode=='avg':
        vec=np.where(cnt[:,None]>0,acc/np.maximum(cnt,1)[:,None],0)
    for scale in [0.5,1.0]:
        Cn=C+(vec*scale)[inv]
        pr=len(overlap_pairs(body,TriMesh(Cn,TC))[0])
        s=L.signed(SP.points(Cn),method='rim')[0]
        print(mode,'scale',scale,'pairs',pr,'viol',(s<0.001).sum(),'deepest',round(-s.min()*1000,2),'max move',round(np.linalg.norm(vec*scale,axis=1).max()*1000,2),'moved',(np.linalg.norm(vec,axis=1)>1e-9).sum())
