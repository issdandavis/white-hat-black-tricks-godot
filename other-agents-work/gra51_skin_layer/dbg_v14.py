import numpy as np, sys
sys.path.insert(0,'.')
import solve7 as S7
from solve7 import solve7
from solve5 import ClosedField
from solve2 import Samples
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
cloths={c:(D[c+'|idle'][54].astype(float),D[c+'|tris']) for c in ['Jules_Hoodie']}
V2,C2,hist,res=solve7(0.0002,V,T,cloths,gap=0.001,skin_share=1.0,verbose=False,max_iter=1,smooth_iters=0)
C,TC=cloths['Jules_Hoodie']; F=ClosedField(C,TC)
SP=Samples(V,T,2)
P=SP.points(V); s,CP,dv=F.signed(P)
P2=SP.points(V2); s2=F.signed(P2)[0]
for t in [4540,6303,4554,841]:
    m=SP.ti==t
    print('tri',t,'samples s before',np.round(s[m]*1000,2).tolist())
    print('       after ',np.round(s2[m]*1000,2).tolist())
    print('       dirs before', dv[m].round(2).tolist())
    print('       corner move mm', np.round((V2[T[t]]-V[T[t]])*1000,2).tolist())
    # neighbours of tri
    vs=set(T[t].tolist())
    nb=[u for u in range(len(T)) if u!=t and len(vs & set(T[u].tolist()))>0]
    for u in nb:
        mu=SP.ti==u
        if (s[mu]<0.001).any():
            j=np.where(mu)[0][np.argmin(s[mu])]
            print('     nb',u,'min s %.2f'%(s[j]*1000),'dir',dv[j].round(2),'need',round((0.0011-s[j])*1000,2))
    j=np.where(m)[0][np.argmin(s[m])]
    print('     own deepest need',round((0.0011-s[j])*1000,2))
