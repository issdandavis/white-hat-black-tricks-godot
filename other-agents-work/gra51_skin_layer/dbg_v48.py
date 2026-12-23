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
bd={t:np.array(out[t]['all'][0][1]) for t in tris}
for t in tris:
    for u in adj[t]:
        if u>t and bd[t]@bd[u]<0:
            # alternatives for each within +3mm of its min
            def alts(x,extra):
                return [(d,np.array(dr)) for d,dr in out[x]['all'] if d<=out[x]['dmin']+extra]
            best=None
            for extra in [0.001,0.002,0.003,0.005,0.008]:
                A=alts(t,extra); B=alts(u,extra)
                bb=None
                for da,dra in A:
                    for db,drb in B:
                        dp=dra@drb
                        if bb is None or dp>bb[0]: bb=(dp,da,db)
                if bb and bb[0]>0.5:
                    best=(extra,bb); break
            print('opp',t,u,'dmin',round(out[t]['dmin']*1000,1),round(out[u]['dmin']*1000,1),'best agreement:', None if best is None else (best[0]*1000, round(best[1][0],2), round(best[1][1]*1000,1), round(best[1][2]*1000,1)))
