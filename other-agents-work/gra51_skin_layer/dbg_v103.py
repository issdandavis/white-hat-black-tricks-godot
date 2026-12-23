"""dbg_v103: interior sag test. For the deepest dense samples: are the corners of their triangle outside?
Also edge lengths, and where on the triangle the sample sits."""
import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z16=np.load('data/snapcopy_v16_final.npz'); c='Jules_Hoodie'
C0=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
states={'original':C0,'v16':Z16[c+'_C']}
for nm,C in states.items():
    SP=Samples(C,TC,6); P=SP.points(C)
    s=L.signed(P,method='rim')[0]
    sv=L.signed(C,method='rim')[0]
    print('\n==',nm,'dense deepest %.2f  vertex deepest %.2f  samples inside %d'%(-s.min()*1000,-sv.min()*1000,(s<0).sum()))
    seen=[]; n=0
    stats=[]
    for j in np.argsort(s):
        if s[j]>-0.003: break
        t=SP.ti[j]; cs=sv[TC[t]]
        el=[np.linalg.norm(C[TC[t][a]]-C[TC[t][(a+1)%3]])*1000 for a in range(3)]
        stats.append((cs.min()>0, cs.max(), -s[j]*1000, max(el)))
        if any(np.linalg.norm(P[j]-q)<0.010 for q in seen): continue
        seen.append(P[j]); n+=1
        if n<=8:
            print('  sample %.2f deep tri %d corner signed mm %s edges mm %s'%(s[j]*1000,t,np.round(cs*1000,2),np.round(el,1)))
    st=np.array(stats)
    print('  samples deeper than 3mm: %d; of those, all 3 corners outside: %d (%.0f%%); median longest edge %.1f mm'%(len(st),st[:,0].sum(),100*st[:,0].mean(),np.median(st[:,3])))
    # corners outside means cs > 0 for all; cs.min()>0
    allout=np.array([np.all(sv[TC[SP.ti[j]]]>0) for j in np.where(s<-0.003)[0]])
    print('  check all-corners-outside share %.0f%%'%(100*allout.mean()))
