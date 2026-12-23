import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
n=len(V)
rows=np.concatenate([T[:,0],T[:,1],T[:,2]]); cols=np.concatenate([T[:,1],T[:,2],T[:,0]])
nc,lab=connected_components(coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n)),directed=False)
LC=SkinLayer(C,TC)
def loops(val):
    A=C[TC]; d=A[:,:,2]-val; S=[]
    for tri,dd in zip(A,d):
        pts=[]
        for i in range(3):
            j=(i+1)%3
            if (dd[i]>0)!=(dd[j]>0):
                t=dd[i]/(dd[i]-dd[j]); pts.append((tri[i]+t*(tri[j]-tri[i]))[:2])
        if len(pts)==2: S.append(pts)
    return S
for comp in (3,5):
  for z in (0.92,0.93,0.94,0.96,0.98,1.00,1.01,1.02):
    P=V[(lab==comp)&(np.abs(V[:,2]-z)<0.003)]
    if len(P)<5: continue
    s=LC.signed(P,method='rim')[0]
    # cluster hand vertices in slice into finger blobs
    xy=P[:,:2]
    tr=cKDTree(xy)
    pairs=tr.query_pairs(0.004)
    g=coo_matrix((np.ones(len(pairs)),([a for a,b in pairs],[b for a,b in pairs])),shape=(len(P),len(P)))
    k,lb=connected_components(g,directed=False)
    out=[]
    for c in range(k):
        m=lb==c
        if m.sum()<3: continue
        out.append((np.round(xy[m].mean(0),3).tolist(), int(m.sum()), round(float(s[m].min()*1000),1), round(float(s[m].max()*1000),1)))
    print('comp',comp,'z',z,'blobs (centroid, n, min signed mm to cloth, max):',out)
