import numpy as np, sys, time
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from scipy.spatial import cKDTree
who,act,fr,c=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
D=np.load(f'data/{who}_anim.npz'); fi=fr-1; W_=who.capitalize()
V=D[f'{W_}_Body|'+act][fi].astype(float); T=D[f'{W_}_Body|tris']
L=SkinLayer(V,T)
body=TriMesh(V,T)
C=D[c+'|'+act][fi].astype(float); TC=D[c+'|tris']
inv,CW,TWc=weld(C,TC)
# triangle solid-outward normal
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
cen=C[TC].mean(1)
wp=winding_batch(cen+1.5e-4*fn,CW,TWc)
nout=fn*np.where(np.abs(wp)>0.5,-1,1)[:,None]
a,b=overlap_pairs(body,TriMesh(C,TC))
ct=np.unique(b)
print(c,'pairs',len(a),'overlapping cloth tris',len(ct),flush=True)
# body triangles near cloth triangles: use body tree
bt_tree=cKDTree(V[T].mean(1))
br=np.linalg.norm(V[T]-V[T].mean(1)[:,None,:],axis=2).max(1)
def sphere(n):
    i=np.arange(n)+0.5
    phi=np.arccos(1-2*i/n); th=np.pi*(1+5**0.5)*i
    return np.concatenate([np.stack([np.cos(th)*np.sin(phi),np.sin(th)*np.sin(phi),np.cos(phi)],1),[[0,0,0]]])
DIRS=sphere(60)
steps=np.arange(0.0005,0.0451,0.0005)
# samples per triangle for gap check
SP=Samples(C,TC,2)
out={}
t0=time.time()
for t in ct:
    vids=np.unique(TC[t])
    # candidate body tris near this cloth tri
    cc=C[TC[t]].mean(0); rr=np.linalg.norm(C[TC[t]]-cc,axis=1).max()
    cand=bt_tree.query_ball_point(cc, rr+br.max()+steps.max()+0.002)
    cand=np.array(cand,int)
    BT=T[cand]
    tri=C[TC[t]]
    best=None; bestgap=None
    # evaluate all dirs x steps in batches: triangle translated
    res=[]
    for dr in DIRS:
        found=None
        for dist in steps:
            P3=tri+dr*dist
            Q=np.broadcast_to(P3,(len(BT),3,3))
            from fastgeom import tri_tri
            hit=tri_tri(np.stack([V[BT[:,0]],V[BT[:,1]],V[BT[:,2]]],1),Q)
            if not hit.any():
                found=dist; break
        if found is not None:
            res.append((found,dr))
    if not res:
        print(' tri',t,'no clear'); continue
    res.sort(key=lambda x:x[0])
    dmin=res[0][0]
    good=[r for r in res if r[0]<=dmin+0.001]
    out[int(t)]=dict(dmin=dmin,dirs=[r[1].tolist() for r in good],all=[(r[0],r[1].tolist()) for r in res])
    print(' tri',t,'min %.1f mm; dirs within 1mm: %d; best dir %s; normal %s dot %.2f'%(dmin*1000,len(good),np.round(res[0][1],2),nout[t].round(2),res[0][1]@nout[t]),flush=True)
print('time',time.time()-t0)
np.save(f'data/dbg_v44_{c}.npy',out,allow_pickle=True)
