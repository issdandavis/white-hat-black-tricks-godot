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
def slicepts(Vv,Tt,z):
    A=Vv[Tt]; d=A[:,:,2]-z; P=[]
    for tri,dd in zip(A,d):
        for i in range(3):
            j=(i+1)%3
            if (dd[i]>0)!=(dd[j]>0):
                t=dd[i]/(dd[i]-dd[j]); P.append((tri[i]+t*(tri[j]-tri[i]))[:2])
    return np.array(P)
for comp,cx,cy in ((3,-0.18,0.01),(5,-0.0,-0.17)):
  for z in (0.925,0.93,0.94,0.96,0.98,1.00,1.02):
    Pb=slicepts(V[lab==comp][0:0] if False else V, T, z)
    # restrict to this component faces
    fc=lab[T[:,0]]==comp
    Pb=slicepts(V,T[fc],z)
    Pc=slicepts(C,TC,z)
    if len(Pb)==0: continue
    sel=np.linalg.norm(Pb-[cx,cy],axis=1)<0.07
    Pb=Pb[sel]
    if len(Pb)<3: continue
    tr=cKDTree(Pb); pairs=tr.query_pairs(0.0035)
    g=coo_matrix((np.ones(len(pairs)),([a for a,b in pairs],[b for a,b in pairs])),shape=(len(Pb),len(Pb)))
    k,lb=connected_components(g,directed=False)
    tc=cKDTree(Pc)
    blobs=[]
    for c in range(k):
        m=lb==c
        if m.sum()<4: continue
        Q=Pb[m]
        s=LC.signed(np.c_[Q,np.full(len(Q),z)],method='rim')[0]
        blobs.append((Q, np.round(Q.mean(0),3).tolist(), round(float(s.min()*1000),1), round(float(s.max()*1000),1)))
    print('comp',comp,'z',z)
    for i,(Q,cen,smin,smax) in enumerate(blobs):
        dcloth=tc.query(Q)[0].min()*1000
        print('   blob',cen,'n',len(Q),'signed to cloth [%.1f, %.1f] nearest cloth %.1f'%(smin,smax,dcloth))
    for i in range(len(blobs)):
        for j in range(i+1,len(blobs)):
            dd=cKDTree(blobs[i][0]).query(blobs[j][0])[0].min()*1000
            if dd<40: print('   gap blob%d-blob%d %.1f mm'%(i,j,dd))
