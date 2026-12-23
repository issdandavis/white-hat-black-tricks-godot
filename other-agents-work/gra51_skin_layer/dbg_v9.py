import numpy as np, sys
sys.path.insert(0,'.')
import solve7 as S7
from solve7 import solve7
from solve5 import ClosedField
from solve2 import Samples
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
cloths={c:(D[c+'|idle'][54].astype(float),D[c+'|tris']) for c in ['Jules_Hoodie']}
states=[]
ot=S7.tri_translate_steps
def hook(*a,**k):
    r=ot(*a,**k); steps.append(r.copy()); return r
steps=[]
S7.tri_translate_steps=hook
V2,C2,hist,res=solve7(0.0002,V,T,cloths,gap=0.001,skin_share=1.0,verbose=False,max_iter=1,smooth_iters=0)
C,TC=cloths['Jules_Hoodie']; F=ClosedField(C,TC)
SP=Samples(V,T,2)
P=SP.points(V); s,CP,dv=F.signed(P)
inside=s<0
print('inside samples',inside.sum())
# classify deepest samples
idx=np.argsort(s)[:400]
from skinclip import weld
invB,VW,TW=weld(V,T)
st=steps[0]
# displacement of each vertex
disp=st[invB]
for i in idx[::40]:
    t=SP.ti[i]
    cs=F.signed(V[T[t]])[0]*1000
    dm=disp[T[t]]*1000
    proj=[np.dot(dm[k],dv[i]) for k in range(3)]
    print('sample s %.2f tri %d bary %s corners s %s | corner disp mm %s | proj on dir %s | dir %s'%(s[i]*1000,t,SP.bw[i].round(2),cs.round(2),np.round(dm,2).tolist(),np.round(proj,2),dv[i].round(2)))
# global: for inside samples, how much did the sample move along its dir
P2=SP.points(V2)
smove=P2-P
proj=np.einsum('ij,ij->i',smove,dv)
print('inside samples: mean move along own dir mm',proj[inside].mean()*1000, 'median', np.median(proj[inside])*1000)
s2=F.signed(P2)[0]
print('inside samples whose s increased', int((s2[inside]>s[inside]+1e-6).sum()), 'decreased', int((s2[inside]<s[inside]-1e-6).sum()))
print('deepest before',s.min()*1000,'after',s2.min()*1000)
# direction consistency: for inside samples, compare dir with cloth outer normal at closest point
