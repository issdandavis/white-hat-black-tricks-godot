import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from skinclip import weld
from fastsolve import adjacency_w
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); body=TriMesh(V,T)
Z=np.load(sys.argv[1]); c='Jules_Hoodie'
C0=Z[c+'_C0']; C=Z[c+'_C']; TC=Z[c+'_TC']
SP=Samples(C,TC,3)
inv,CW,TW=weld(C,TC)
key=np.round(C,6); u,inv=np.unique(key,axis=0,return_inverse=True)
CW=np.zeros((inv.max()+1,3)); CW[inv]=C
TW=inv[TC]
E=adjacency_w(TW); nw=len(CW)
nb=[[] for _ in range(nw)]
for a,b in E: nb[a].append(b)
def stats(Cx):
    p=len(overlap_pairs(body,TriMesh(Cx,TC))[0]); s=L.signed(SP.points(Cx),method='rim')[0]
    return p,int((s<0.001-1e-5).sum()),round(-s.min()*1000,2),round(np.linalg.norm(Cx-C0,axis=1).max()*1000,1)
print('start',stats(C))
P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
# deep samples
deep=np.where(s<-0.002)[0]
for rings in [0,1,2,3]:
  for scale in [0.5,1.0]:
    X=np.zeros((nw,3)); W=np.zeros(nw)
    for j in deep:
        ex=CP[j]-P[j]; dist=np.linalg.norm(ex)
        if dist<1e-9: continue
        vec=ex/dist*(dist+0.0012)*scale
        # weight by bary
        for q in range(3):
            v=inv[TC[SP.ti[j],q]]
            # spread
            S={v:1.0}; frontier={v}
            for r in range(rings):
                nxt=set()
                for u_ in frontier:
                    for w_ in nb[u_]:
                        if w_ not in S: S[w_]=1-(r+1)/(rings+1); nxt.add(w_)
                frontier=nxt
            for w_,wt in S.items():
                X[w_]+=vec*wt; W[w_]+=wt
    m=W>0
    X[m]/=W[m,None]
    Cn=C+X[inv]
    print('rings',rings,'scale',scale,stats(Cn),flush=True)
