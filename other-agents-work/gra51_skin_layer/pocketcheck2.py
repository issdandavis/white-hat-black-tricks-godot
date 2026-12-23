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
tree=cKDTree(C)
A=C[TC[:,0]];E1=C[TC[:,1]]-A;E2=C[TC[:,2]]-A
def ray(o,d,tmax=1.0):
    h=np.cross(d,E2); a=np.einsum('ij,ij->i',E1,h)
    ok=np.abs(a)>1e-14
    f=np.where(ok,1.0/np.where(ok,a,1),0)
    s=o-A; u=f*np.einsum('ij,ij->i',s,h)
    q=np.cross(s,E1); v=f*(q@d); t=f*np.einsum('ij,ij->i',E2,q)
    m=ok&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>1e-6)&(t<tmax)
    return np.sort(t[m])
rng=np.random.default_rng(0)
dirs=rng.normal(size=(9,3)); dirs/=np.linalg.norm(dirs,axis=1,keepdims=True)
for comp in (3,5):
    P=V[lab==comp]
    s=LC.signed(P,method='rim')[0]
    outside_solid=s>0.0005
    # cavity if every ray hits cloth
    res=[]
    for p in P[outside_solid]:
        hits=[len(ray(p,d)) for d in dirs]
        res.append(min(hits)>0)
    res=np.array(res)
    Q=P[outside_solid]
    print('comp',comp,'hand verts',len(P),'in cloth solid',int((s<0).sum()),'outside solid',len(Q),'of which enclosed by hoodie (cavity)',int(res.sum()))
    if res.any():
        print('   cavity verts bbox',np.round(Q[res].min(0),3),np.round(Q[res].max(0),3),' z percentiles',np.round(np.percentile(Q[res][:,2],[0,50,100]),3))
    if (~res).any():
        print('   truly outside verts z range', np.round(Q[~res][:,2].min(),3), np.round(Q[~res][:,2].max(),3))
