import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
from fastlayer import winding_batch
D=np.load('data/jules_anim.npz')
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TW=weld(C,TC)
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
tris=sorted(out)
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
cen=C[TC].mean(1)
wp=winding_batch(cen+1.5e-4*fn,CW,TW)
nout=fn*np.where(np.abs(wp)>0.5,-1,1)[:,None]
# wall type: march along +nout from centroid; reenter within 8mm?
ts=np.arange(0.0004,0.008,0.0004)
Q=(cen[:,None,:]+ts[None,:,None]*nout[:,None,:]).reshape(-1,3)
w=np.abs(winding_batch(Q,CW,TW)).reshape(len(cen),len(ts))>0.5
inner=np.zeros(len(cen),bool)
for a in range(len(cen)):
    o=~w[a]
    if o.any():
        k=np.argmax(o)
        if w[a][k:].any(): inner[a]=True
edges={}
for ti,t in enumerate(TW):
    for k in range(3):
        e=tuple(sorted((t[k],t[(k+1)%3])))
        edges.setdefault(e,[]).append(ti)
bd={t:np.array(out[t]['all'][0][1]) for t in tris}
stats={}
for e,ts2 in edges.items():
    for i in range(len(ts2)):
        for j in range(i+1,len(ts2)):
            a,b=ts2[i],ts2[j]
            if a in bd and b in bd:
                key=(bool(inner[a]),bool(inner[b]))
                stats.setdefault(key,[]).append(bd[a]@bd[b])
for k,v in stats.items():
    v=np.array(v)
    print('wall types',k,'pairs',len(v),'dot pct',np.percentile(v,[0,25,50,75,100]).round(2),'neg',(v<0).sum())
print('inner wall overlapping tris',sum(inner[t] for t in tris),'of',len(tris))
# also: vertex sharing (not edge) adjacency
# For each overlapping tri, list best dir and wall
for t in tris:
    pass
# check pair of opposite adjacent
for e,ts2 in edges.items():
    for i in range(len(ts2)):
        for j in range(i+1,len(ts2)):
            a,b=ts2[i],ts2[j]
            if a in bd and b in bd and bd[a]@bd[b]< -0.5:
                print('opp',a,b,'walls',inner[a],inner[b],'dirs',bd[a].round(2),bd[b].round(2),'dmin',round(out[a]['dmin']*1000,1),round(out[b]['dmin']*1000,1),'shared edge',e, 'normals',nout[a].round(2),nout[b].round(2))
