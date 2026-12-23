import numpy as np, sys
sys.path.insert(0,'.')
import solve8 as S8
from solve8 import solve8
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
cloths={c:(D[c+'|idle'][54].astype(float),D[c+'|tris']) for c in ['Jules_Hoodie']}
snaps=[]
orig=S8.overlap_pairs
C2,hist,res=solve8(V,T,cloths,gap=0.001,max_iter=25,verbose=False)
C0=cloths['Jules_Hoodie'][0]; TC=cloths['Jules_Hoodie'][1]; C=C2['Jules_Hoodie']
L=SkinLayer(V,T)
SP=Samples(C0,TC,3)
P0=SP.points(C0); s0,CP0,fi0,N0,d0=L.signed(P0,method='rim')
P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
from fastsolve import outward_dirs
od0=outward_dirs(P0,s0,CP0,N0,N0)
for i in np.argsort(s)[:8]:
    t=SP.ti[i]
    print('after: s %.2f tri %d bary %s | before s at same sample %.2f | corners s before %s after %s'%(s[i]*1000,t,SP.bw[i].round(2),s0[i]*1000,np.round(L.signed(C0[TC[t]],method='rim')[0]*1000,2),np.round(L.signed(C[TC[t]],method='rim')[0]*1000,2)))
    print('    corner move mm',np.round((C[TC[t]]-C0[TC[t]])*1000,2).tolist(),' sample move',np.round((P[i]-P0[i])*1000,2))
    j=np.where(SP.ti==t)[0]
    print('    dirs of samples on tri before',od0[j].round(2).tolist())
    print('    s of samples on tri before',np.round(s0[j]*1000,2).tolist())
    print('    closest body face before',fi0[j].tolist())
np.savez('data/dbg_v16.npz',C0=C0,C=C,TC=TC)
