import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
o=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
print(list(o[list(o)[0]].keys()))
D=np.load('data/jules_anim.npz')
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
inv,CW,TW=weld(C,TC); fw=inv[TC]
emap={}
for ti,t in enumerate(fw):
    for q in range(3):
        emap.setdefault(tuple(sorted((t[q],t[(q+1)%3]))),[]).append(ti)
tadj=[set() for _ in fw]
for e,ts in emap.items():
    for a in ts:
        for b in ts:
            if a!=b: tadj[a].add(b)
S=set(o)
seen=set(); comps=[]
for t in S:
    if t in seen: continue
    st=[t]; comp=[]; seen.add(t)
    while st:
        u=st.pop(); comp.append(u)
        for v in tadj[u]:
            if v in S and v not in seen: seen.add(v); st.append(v)
    comps.append(comp)
def best(t):
    d=o[t]; i=int(np.argmin([np.linalg.norm(x) for x in d['dirs']])) if 'dirs' in d else 0
    return np.array(d['dirs'][i])
for comp in sorted(comps,key=len,reverse=True):
    B=np.array([best(t)*o[t]['dmin'] for t in comp])
    n=np.linalg.norm(B,axis=1)
    m=B.mean(0)
    # best common direction: direction maximizing min projection
    print('comp',len(comp),'dmins mm',np.round(np.sort(n)*1000,1).tolist())
    print('   centroid of tris',np.round(C[TC[comp]].mean((0,1)),3),' mean translation',np.round(m*1000,2),'mm')
    U=B/n[:,None]
    # pairwise dot
    dots=U@U.T
    print('   dir dots min %.2f median %.2f'%(dots.min(),np.median(dots)))
