import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load('data/snapcopy_v13_b.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
SP=Samples(C1,TC,3)
P1=SP.points(C1); s1,CP,fi,N,d=L.signed(P1,method='rim')
P0=SP.points(C0)
for t in [6993,2832,2460]:
    j=np.where(SP.ti==t)[0]
    k=j[np.argmin(s1[j])]
    print('tri',t,'deepest sample bary',SP.bw[k].round(2),'s1 %.2f'%(s1[k]*1000))
    ex=CP[k]-P1[k]; exn=ex/np.linalg.norm(ex)
    print('  exit now',exn.round(2),'dist to surface %.2f'%(np.linalg.norm(ex)*1000))
    cm=(C1[TC[t]]-C0[TC[t]])*1000
    print('  corner moves',cm.round(1).tolist())
    print('  corner move projected on exit',np.round(cm/1000@exn*1000,1))
    # plane normal
    n=np.cross(C1[TC[t][1]]-C1[TC[t][0]],C1[TC[t][2]]-C1[TC[t][0]]); n/=np.linalg.norm(n)
    print('  tri normal',n.round(2),'exit dot normal',round(exn@n,2))
    # nearest body surface normal
    print('  body pseudo normal',N[k].round(2))
    # positions
    print('  corners now',C1[TC[t]].round(3).tolist(),'orig',C0[TC[t]].round(3).tolist())
