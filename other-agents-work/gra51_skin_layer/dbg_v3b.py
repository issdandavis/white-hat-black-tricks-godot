import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
import solve2
from fastlayer import SkinLayer
from fastgeom import TriMesh
D=np.load('/workspace/gra51_skin_layer/data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); body=TriMesh(V,T)
C0=D['Jules_Jeans|idle'][54].astype(float); TC=D['Jules_Jeans|tris']
snaps={}
orig=solve2.sample_measure
def hook(layer,C,TC,SP,gap,body=None):
    snaps[len(snaps)]=C.copy()
    return orig(layer,C,TC,SP,gap,body)
solve2.sample_measure=hook
C2,hist,res=solve2.solve2(L,C0,TC,gap=0.001,body=body,max_iter=40)
SP=solve2.Samples(C0,TC,3)
for k in [0,1,2,5,10,20,30,40]:
    if k not in snaps: continue
    C=snaps[k]
    P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
    i=int(np.argmin(s)); t=SP.ti[i]
    print('it',k,'deepest s mm %.2f'%(s[i]*1000),'tri',t,'bary',SP.bw[i],'moved mm',np.round(np.linalg.norm(C[TC[t]]-C0[TC[t]],axis=1)*1000,2), 'verts s', np.round(L.signed(C[TC[t]],method='rim')[0]*1000,2))
    # deepest 200 samples: triangle ids
    if k in (0,40):
        idx=np.argsort(s)[:300]
        print('   tris holding 300 deepest samples:',np.unique(SP.ti[idx]).tolist()[:40])
np.savez('data/dbg_v3_snaps.npz',**{str(k):v for k,v in snaps.items()},TC=TC)
