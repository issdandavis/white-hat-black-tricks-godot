import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
body=TriMesh(V,T)
c=sys.argv[1]
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TWc=weld(C,TC)
fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
cen=C[TC].mean(1)
wp=winding_batch(cen+1.5e-4*fn,CW,TWc)
nout=fn*np.where(np.abs(wp)>0.5,-1,1)[:,None]
a,b=overlap_pairs(body,TriMesh(C,TC))
ct=np.unique(b)
print(c,'overlapping cloth tris',len(ct))
SP=Samples(C,TC,3); P=SP.points(C)
s,CP,fi,N,d=L.signed(P,method='rim')
od=outward_dirs(P,s,CP,N,N)
# for each overlapping cloth tri, find minimal translation along candidate directions that removes overlap of THAT triangle with body
# candidate directions: +-nout, +-exit dir of deepest sample, and +-tangent dirs
def tri_overlap_count(Ct):
    aa,bb=overlap_pairs(body,TriMesh(Ct,TC))
    return bb
rng=np.random.default_rng(0)
# fibonacci sphere
def sphere(n=26):
    i=np.arange(n)+0.5
    phi=np.arccos(1-2*i/n); th=np.pi*(1+5**0.5)*i
    return np.stack([np.cos(th)*np.sin(phi),np.sin(th)*np.sin(phi),np.cos(phi)],1)
DIRS=sphere(40)
stats=[]
for t in ct[:int(sys.argv[2]) if len(sys.argv)>2 else 12]:
    vids=TC[t]
    best=[]
    for di,dr in enumerate(DIRS):
        for dist in np.arange(0.001,0.0401,0.001):
            Cn=C.copy(); Cn[vids]=C[vids]+dr*dist
            bb=tri_overlap_count(Cn)
            if not (bb==t).any():
                best.append((dist,dr)); break
    if not best:
        print(' tri',t,'no clearing translation <40mm'); continue
    best.sort(key=lambda x:x[0])
    dd,dr=best[0]
    j=np.where(SP.ti==t)[0]
    k=j[np.argmin(s[j])]
    print(' tri',t,'min clearing translation %.0f mm dir %s | cloth normal %s dot %.2f | deepest sample exit %s dot %.2f | s %.2f'%(dd*1000,dr.round(2),nout[t].round(2),dr@nout[t],od[k].round(2),dr@od[k],s[k]*1000))
    # also check the translation doesn't create new overlaps elsewhere? skip
