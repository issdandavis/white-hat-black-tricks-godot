import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from solve2 import Samples
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
body=TriMesh(V,T)
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TW=weld(C,TC); nw=len(CW)
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
tris=sorted(out)
# components
emap={}
for ti,t in enumerate(TW):
    for k in range(3):
        e=tuple(sorted((t[k],t[(k+1)%3]))); emap.setdefault(e,[]).append(ti)
adj={t:set() for t in tris}
for e,ts in emap.items():
    for a in ts:
        for b in ts:
            if a!=b and a in adj and b in adj: adj[a].add(b)
seen=set(); comps=[]
for t in tris:
    if t in seen: continue
    st=[t]; comp=[]; seen.add(t)
    while st:
        u=st.pop(); comp.append(u)
        for v in adj[u]:
            if v not in seen: seen.add(v); st.append(v)
    comps.append(comp)
SP=Samples(C,TC,3)
base=len(overlap_pairs(body,TriMesh(C,TC))[0])
print('base pairs',base)
# vertex adjacency rings
from fastsolve import adjacency_w
E=adjacency_w(TW)
nb=[[] for _ in range(nw)]
for a,b in E: nb[a].append(b)
def grow(vs,rings):
    S=set(vs)
    for _ in range(rings):
        S|=set(x for v in list(S) for x in nb[v])
    return S
for ci,comp in enumerate(comps):
    # candidate directions: best dirs of member triangles
    dirs=[]
    for t in comp:
        for dist,dr in out[t]['all'][:6]:
            dirs.append(np.array(dr))
    verts=set(TW[comp].ravel().tolist())
    for rings in [0,2,4]:
        S=grow(verts,rings)
        idx=np.array(sorted(S))
        # weights: 1 inside, falloff outside
        w=np.zeros(nw); w[list(verts)]=1
        frontier=set(verts)
        for r in range(rings):
            nxt=set(x for v in frontier for x in nb[v])-frontier
            for v in nxt: w[v]=max(w[v],1-(r+1)/(rings+1))
            frontier|=nxt
        best=None
        for dr in dirs:
            for dist in np.arange(0.002,0.0301,0.002):
                Cn=C.copy()
                Cn+= (w[:,None]*dr*dist)[inv]
                pr=len(overlap_pairs(body,TriMesh(Cn,TC))[0])
                if best is None or pr<best[0]: best=(pr,dist,dr,rings)
        print('comp',ci,'n',len(comp),'rings',rings,'verts',len(S),'best total pairs',best[0],'dist mm',best[1]*1000,'dir',best[2].round(2),flush=True)
