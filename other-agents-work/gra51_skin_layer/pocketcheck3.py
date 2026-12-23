import numpy as np, sys
sys.path.insert(0,'.')
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
n=len(V)
rows=np.concatenate([T[:,0],T[:,1],T[:,2]]); cols=np.concatenate([T[:,1],T[:,2],T[:,0]])
nc,lab=connected_components(coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n)),directed=False)
def segs(val):
    A=C[TC]; d=A[:,:,2]-val; out=[]
    for tri,dd in zip(A,d):
        pts=[]
        for i in range(3):
            j=(i+1)%3
            if (dd[i]>0)!=(dd[j]>0):
                t=dd[i]/(dd[i]-dd[j]); pts.append(tri[i]+t*(tri[j]-tri[i]))
        if len(pts)==2: out.append([pts[0][:2],pts[1][:2]])
    return np.array(out)
def loops(S,tol=1e-6):
    # chain segments into loops
    from collections import defaultdict
    key=lambda p:(round(p[0]/tol),round(p[1]/tol))
    adj=defaultdict(list)
    for i,(a,b) in enumerate(S):
        adj[key(a)].append((i,1)); adj[key(b)].append((i,0))
    used=set(); L=[]
    for i in range(len(S)):
        if i in used: continue
        used.add(i); pts=[S[i][0],S[i][1]]
        while True:
            k=key(pts[-1]); nxt=None
            for j,e in adj[k]:
                if j not in used: nxt=(j,e); break
            if nxt is None: break
            used.add(nxt[0]); pts.append(S[nxt[0]][1-nxt[1]])
        L.append(np.array(pts))
    return L
for z in (0.91,0.93,0.95,0.975,1.00,1.02):
    S=segs(z); L=loops(S)
    info=[]
    for lp in L:
        if len(lp)<3: continue
        area=0.5*abs(np.dot(lp[:,0],np.roll(lp[:,1],1))-np.dot(lp[:,1],np.roll(lp[:,0],1)))
        info.append((area,lp))
    info.sort(key=lambda x:-x[0])
    line='z %.3f loops %d areas %s'%(z,len(info),[round(a*1e4,1) for a,_ in info[:4]])
    for comp in (3,5):
        P=V[(lab==comp)&(np.abs(V[:,2]-z)<0.004)]
        if not len(P) or not info: line+=' | comp %d n %d'%(comp,len(P)); continue
        inside=[]
        for a,lp in info[:2]:
            x=P[:,0]; y=P[:,1]; c=np.zeros(len(P),bool)
            for k in range(len(lp)-1):
                x1,y1=lp[k]; x2,y2=lp[k+1]
                cond=((y1>y)!=(y2>y))
                xin=np.where(cond, x1+(y-y1)*(x2-x1)/np.where(y2!=y1,y2-y1,1), np.inf)
                c^= cond & (x<xin)
            inside.append(c)
        cnt=[int(x.sum()) for x in inside]
        line+=' | comp %d n %d inside loops %s'%(comp,len(P),cnt)
    print(line)
