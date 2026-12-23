import numpy as np, sys
sys.path.insert(0,'.')
import solve7 as S7
from solve7 import solve7
from solve5 import ClosedField
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
cloths={c:(D[c+'|idle'][54].astype(float),D[c+'|tris']) for c in ['Jules_Hoodie','Jules_Jeans']}
steps=[]
ot=S7.tri_translate_steps
def hook(*a,**k):
    r=ot(*a,**k); steps.append(r.copy()); return r
S7.tri_translate_steps=hook
V2,C2,hist,res=solve7(0.0002,V,T,cloths,gap=0.001,skin_share=1.0,verbose=False,max_iter=3)
from skinclip import weld
invB,VW,TW=weld(V,T)
for i,st in enumerate(steps):
    print('step',i,'welded verts moved',int((np.linalg.norm(st,axis=1)>0).sum()),'max mm',np.linalg.norm(st,axis=1).max()*1000)
# deepest body samples
from solve2 import Samples
SP=Samples(V,T,2)
for c in cloths:
    C,TC=cloths[c]
    F=ClosedField(C,TC)
    for nm,Vx in [('before',V),('after3',V2)]:
        P=SP.points(Vx); s,CP,dv=F.signed(P)
        i=int(np.argmin(s)); t=SP.ti[i]
        print(c,nm,'deepest sample s %.3f'%(s[i]*1000),'tri',t,'bary',SP.bw[i].round(2),'corners s',np.round(F.signed(Vx[T[t]])[0]*1000,2),'corner move mm',np.round(np.linalg.norm(Vx[T[t]]-V[T[t]],axis=1)*1000,2))
        # direction of deepest
        print('    dir',dv[i].round(2))
    # how many samples inside
    P=SP.points(V2); s=F.signed(P)[0]; print('  samples inside after',int((s<0).sum()),'before',int((F.signed(SP.points(V))[0]<0).sum()))
