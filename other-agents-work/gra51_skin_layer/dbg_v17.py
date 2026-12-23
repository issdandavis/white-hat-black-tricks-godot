import numpy as np, sys
sys.path.insert(0,'.')
import solve8 as S8
from solve8 import solve8
from solve2 import Samples
from fastlayer import SkinLayer
from fastsolve import outward_dirs
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
cloths={c:(D[c+'|idle'][54].astype(float),D[c+'|tris']) for c in ['Jules_Hoodie']}
NIT=int(sys.argv[1]) if len(sys.argv)>1 else 25
C2,hist,res=solve8(V,T,cloths,gap=0.001,max_iter=NIT,verbose=False)
C0=cloths['Jules_Hoodie'][0]; TC=cloths['Jules_Hoodie'][1]; C=C2['Jules_Hoodie']
L=SkinLayer(V,T)
SP=Samples(C0,TC,3)
P0=SP.points(C0); s0,CP0,fi0,N0,d0=L.signed(P0,method='rim')
P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
od=outward_dirs(P,s,CP,N,N)
mv=C-C0
print('moved verts',(np.linalg.norm(mv,axis=1)>1e-6).sum(),'max move mm',np.linalg.norm(mv,axis=1).max()*1000)
print('deepest before %.2f after %.2f'%(-s0.min()*1000,-s.min()*1000))
for i in np.argsort(s)[:8]:
    t=SP.ti[i]
    print('after: s %.2f tri %d bary %s | before s at same sample %.2f | corners s before %s after %s'%(s[i]*1000,t,SP.bw[i].round(2),s0[i]*1000,np.round(L.signed(C0[TC[t]],method='rim')[0]*1000,2),np.round(L.signed(C[TC[t]],method='rim')[0]*1000,2)))
    print('    corner move mm',np.round(mv[TC[t]]*1000,2).tolist(),' sample move',np.round((P[i]-P0[i])*1000,2),' outdir now',od[i].round(2), 'proj of sample move on outdir', round(float((P[i]-P0[i])@od[i])*1000,2))
    j=np.where(SP.ti==t)[0]
    print('    s of samples on tri before',np.round(s0[j]*1000,2).tolist())
    print('    s of samples on tri after ',np.round(s[j]*1000,2).tolist())
# displacement stats of inside samples
ins=s0<0
proj=np.einsum('ij,ij->i',P-P0,outward_dirs(P0,s0,CP0,N0,N0))
print('inside-before samples',ins.sum(),'mean move along own initial outdir mm',proj[ins].mean()*1000)
# one more iteration, instrumented
import solve7
NPZ=dict(C0=C0,C=C,TC=TC)
np.savez('data/dbg_v17.npz',**NPZ)
