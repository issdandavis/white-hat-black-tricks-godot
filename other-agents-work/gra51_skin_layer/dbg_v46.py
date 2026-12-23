import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
D=np.load('data/jules_anim.npz')
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TW=weld(C,TC)
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
tris=sorted(out)
edges={}
for ti,t in enumerate(TW):
    for k in range(3):
        e=tuple(sorted((t[k],t[(k+1)%3])))
        edges.setdefault(e,[]).append(ti)
adj={t:set() for t in tris}
for e,ts in edges.items():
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
# candidate dirs: sphere
def sphere(n):
    i=np.arange(n)+0.5
    phi=np.arccos(1-2*i/n); th=np.pi*(1+5**0.5)*i
    return np.stack([np.cos(th)*np.sin(phi),np.sin(th)*np.sin(phi),np.cos(phi)],1)
SD=sphere(200)
for comp in comps:
    # for each candidate direction, cost = sum over tris of distance needed along that direction (min over the tri's clearing (dist,dir) whose dir is close to candidate)
    best=None
    for cd in SD:
        cost=0; mx=0; ok=True
        for t in comp:
            allr=out[t]['all']
            # a translation dist*dir clears; along cd, the needed distance is unknown; approximate: if some clearing translation has dir close to cd, use its dist / dot
            bestd=None
            for dist,dr in allr:
                dr=np.array(dr); dp=dr@cd
                if dp>0.5:
                    # moving along cd by dist/dp moves by dist along dr plus perpendicular; not guaranteed. use dist/dp as estimate
                    v=dist/dp
                    if bestd is None or v<bestd: bestd=v
            if bestd is None:
                ok=False; break
            cost+=bestd; mx=max(mx,bestd)
        if ok and (best is None or cost<best[0]):
            best=(cost,cd,mx)
    if best is None:
        print('comp',len(comp),'no common direction')
    else:
        print('comp n',len(comp),'common dir',best[1].round(2),'sum cost mm',round(best[0]*1000,1),'max cost mm',round(best[2]*1000,1),'sum min mm',round(sum(out[t]['dmin'] for t in comp)*1000,1))
