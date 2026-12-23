import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
D=np.load('data/jules_anim.npz')
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TW=weld(C,TC)
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
tris=sorted(out)
dm=np.array([out[t]['dmin'] for t in tris])*1000
print('tris',len(tris),'dmin mm pct',np.percentile(dm,[0,25,50,75,100]).round(1))
# adjacency of overlapping tris via shared welded edges
edges={}
for ti,t in enumerate(TW):
    for k in range(3):
        e=tuple(sorted((t[k],t[(k+1)%3])))
        edges.setdefault(e,[]).append(ti)
adj={t:set() for t in tris}
for e,ts in edges.items():
    for a in ts:
        for b in ts:
            if a!=b and a in adj and b in adj:
                adj[a].add(b)
# connected components
seen=set(); comps=[]
for t in tris:
    if t in seen: continue
    st=[t]; comp=[]
    seen.add(t)
    while st:
        u=st.pop(); comp.append(u)
        for v in adj[u]:
            if v not in seen: seen.add(v); st.append(v)
    comps.append(comp)
print('components',len(comps),[len(x) for x in comps])
# direction agreement between adjacent overlapping tris: best dir
bd={t:np.array(out[t]['all'][0][1]) for t in tris}
dots=[]
for t in tris:
    for u in adj[t]:
        if u>t: dots.append(bd[t]@bd[u])
dots=np.array(dots)
print('adjacent pairs',len(dots),'dot pct',np.percentile(dots,[0,10,25,50,75,100]).round(2),'neg',(dots<0).sum())
# for each tri, is there a direction within 1mm of min that agrees with neighbor? 
for comp in comps:
    cc=np.array([CW[TW[t]].mean(0) for t in comp])
    print(' comp n',len(comp),'center mm',np.round(cc.mean(0)*1000,1),'dmin pct',np.percentile([out[t]['dmin']*1000 for t in comp],[0,50,100]).round(1))
    # mean direction
    m=np.mean([bd[t]*out[t]['dmin'] for t in comp],axis=0)
    print('   weighted mean dir',np.round(m/np.linalg.norm(m),2), 'mean resultant length', round(np.linalg.norm(np.mean([bd[t] for t in comp],axis=0)),2))
