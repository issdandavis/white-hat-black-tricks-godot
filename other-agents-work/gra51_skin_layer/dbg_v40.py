import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import winding_batch
from skinclip import weld
from solve2 import Samples
from fastlayer import SkinLayer
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TWc=weld(C,TC); nw=len(CW)
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]])
NW=np.zeros((nw,3)); fw=inv[TC]
for k in range(3): np.add.at(NW,fw[:,k],fn)
NW/=np.linalg.norm(NW,axis=1,keepdims=True)+1e-12
wv=winding_batch(CW+3e-4*NW,CW,TWc)
NW=NW*np.where(np.abs(wv)>0.5,-1,1)[:,None]
# for cloth vertices near contact, cast ray along +NW and -NW and see which leaves the garment shell and goes to outside world vs into garment interior
SP=Samples(C,TC,2); P=SP.points(C)
s=L.signed(P,method='rim')[0]
ins=P[s<0]
from scipy.spatial import cKDTree
tree=cKDTree(CW)
dd,vi=tree.query(ins)
vi=np.unique(vi)
print('verts near inside samples',len(vi))
# For each such vertex, march along +NW: after leaving shell (~3mm) is it outside garment? The garment interior is enclosed by inner wall.
# Determine by: along direction, after exiting shell, does it hit shell again (then it went into interior) or not (outside world)
ts=np.arange(0.0005,0.08,0.0005)
for nm,sg in [('+NW',1),('-NW',-1)]:
    Q=(CW[vi][:,None,:]+ts[None,:,None]*sg*NW[vi][:,None,:]).reshape(-1,3)
    w=np.abs(winding_batch(Q,CW,TWc)).reshape(len(vi),len(ts))>0.5
    # count transitions outside->inside after initial
    reenter=[]
    for a in range(len(vi)):
        row=w[a]
        # start may be inside shell
        k=0
        while k<len(ts) and row[k]: k+=1
        re=False
        if k<len(ts):
            re=row[k:].any()
        reenter.append(re)
    reenter=np.array(reenter)
    print(nm,'re-enters shell later (went into garment interior):',reenter.sum(),'of',len(vi))
