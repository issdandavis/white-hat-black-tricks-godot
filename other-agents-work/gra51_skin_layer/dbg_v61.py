import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from scipy.sparse import coo_matrix, eye
from scipy.sparse.linalg import spsolve
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
LB=SkinLayer(V,T); body=TriMesh(V,T)
SP=Samples(C,TC,3); gap=0.001
inv,CW,TW=weld(C,TC); nw=len(CW); fw=inv[TC]
E=adjacency_w(TW)
emap={}
for ti,t in enumerate(fw):
    for q in range(3): emap.setdefault(tuple(sorted((t[q],t[(q+1)%3]))),[]).append(ti)
tadj=[set() for _ in fw]
for e,ts in emap.items():
    for a in ts:
        for b in ts:
            if a!=b: tadj[a].add(b)
cands=np.load('data/dbg_v57_cands.npy',allow_pickle=True).item()
active=sorted(cands)
extra_margin=0.002
choice={t:min(cands[t],key=lambda c:c[0]) for t in active if cands[t]}
for sweep in range(4):
    for t in active:
        if t not in choice: continue
        nb=[choice[u][1]*choice[u][0] for u in tadj[t] if u in choice]
        if not nb: continue
        ref=np.sum(nb,axis=0); nr_=np.linalg.norm(ref)
        if nr_<1e-12: continue
        ref/=nr_
        dmin=min(cc[0] for cc in cands[t])
        pool=[cc for cc in cands[t] if cc[0]<=dmin+extra_margin]
        choice[t]=max(pool,key=lambda cc:(cc[1]@ref)-0.03*(cc[0]-dmin)/0.001)
pr0=pair_through_shell(CW,TW)
def reps(couple):
    if not couple: return np.arange(nw)
    rep=np.arange(nw)
    for a in range(nw):
        b=pr0[a]; rb=rep[b]
        if rep[a]!=rb: rep[rep==rb]=rep[a]
    return np.unique(rep,return_inverse=True)[1]
def field(couple,lam,wd=True):
    rep=reps(couple); nr=rep.max()+1
    diag=np.zeros(nr); rhs=np.zeros((nr,3))
    for t,(dist,dr) in choice.items():
        w=1.0+(dist/0.002 if wd else 0)
        for v in fw[t]:
            diag[rep[v]]+=w; rhs[rep[v]]+=w*dr*dist
    ea=rep[E[:,0]]; eb=rep[E[:,1]]; m=ea!=eb; ea,eb=ea[m],eb[m]
    o=np.ones(len(ea))
    L=coo_matrix((np.concatenate([o,o,-o,-o]),(np.concatenate([ea,eb,ea,eb]),np.concatenate([ea,eb,eb,ea]))),shape=(nr,nr)).tocsr()
    A=coo_matrix((diag,(np.arange(nr),np.arange(nr))),shape=(nr,nr)).tocsr()+lam*L+1e-4*eye(nr)
    X=np.stack([spsolve(A.tocsc(),rhs[:,d]) for d in range(3)],1)
    return X[rep]
def ev(Cn):
    p=len(overlap_pairs(body,TriMesh(Cn,TC))[0]); s=LB.signed(SP.points(Cn),method='rim')[0]
    return p,int((s<gap-1e-5).sum()),round(float(-s.min()*1000),2),round(float(np.linalg.norm(Cn-C,axis=1).max()*1000),2)
print('base',ev(C))
# how well does field realize triangle translations
for couple in [False,True]:
  for lam in [0.1,0.5,2.0]:
    X=field(couple,lam)
    err=[]
    for t,(dist,dr) in choice.items():
        cen=X[fw[t]].mean(0); err.append(np.linalg.norm(cen-dr*dist)*1000)
    line=[]
    for f in [0.25,0.5,0.75,1.0]:
        line.append((f,)+ev(C+f*X[inv]))
    print('couple',couple,'lam',lam,'centroid err mm median %.2f max %.2f'%(np.median(err),np.max(err)),'field max %.1f'%(np.linalg.norm(X,axis=1).max()*1000), line, flush=True)
