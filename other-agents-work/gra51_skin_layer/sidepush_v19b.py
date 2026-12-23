"""sidepush_v19b: same consistent-side push as sidepush_v19, but measured on local dense samples
(triangles within 120 mm of any deep cluster) so global depth of untouched clusters does not hide
per-cluster changes. Also reports per-cluster deepest."""
import numpy as np, sys, time
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.cluster.hierarchy import fcluster, linkage
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C0=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
L=SkinLayer(V,T)
SP=Samples(C0,TC,6); P=SP.points(C0)
s,cp,tri,n,_=L.signed(P,method='rim')
d=s<-0.003
Q=P[d]; CP=cp[d]
cl=fcluster(linkage(Q,method='single'),0.025,criterion='distance')
clusters=[]
for c in range(1,cl.max()+1):
    m=cl==c
    ex=CP[m]-Q[m]; ex/=np.linalg.norm(ex,axis=1,keepdims=True)
    u,sv,vt=np.linalg.svd(ex-ex.mean(0),full_matrices=False); ax=vt[0]; sg=np.sign(ex@ax)
    a=ex[sg>=0].mean(0); b=ex[sg<0].mean(0); a/=np.linalg.norm(a); b/=np.linalg.norm(b)
    clusters.append(dict(ctr=Q[m].mean(0), dirs=[a,b,-a,-b]))
ctrs=np.array([c['ctr'] for c in clusters])
tc_cent=C0[TC].mean(1)
near=np.min(np.linalg.norm(tc_cent[:,None,:]-ctrs[None],axis=2),axis=1)<0.12
lt=np.where(near)[0]
print('local tris',len(lt),'of',len(TC),flush=True)
SPl=Samples(C0,TC[lt],6)
def loc_pts(Cm):
    return SPl.points(Cm)
sl0=L.signed(loc_pts(C0),method='rim')[0]
clear0=sl0>-0.001
print('local original deepest %.2f'%(max(0,-sl0.min()*1000)),flush=True)
def cluster_of(pts):
    return np.argmin(np.linalg.norm(pts[:,None,:]-ctrs[None],axis=2),axis=1)
lab0=cluster_of(loc_pts(C0))
E=np.concatenate([TC[:,[0,1]],TC[:,[1,2]],TC[:,[2,0]]])
el0=np.linalg.norm(C0[E[:,0]]-C0[E[:,1]],axis=1)
fn0=np.cross(C0[TC[:,1]]-C0[TC[:,0]],C0[TC[:,2]]-C0[TC[:,0]])
def evaluate(Cm):
    Pl=loc_pts(Cm)
    ss=L.signed(Pl,method='rim')[0]
    el=np.linalg.norm(Cm[E[:,0]]-Cm[E[:,1]],axis=1); r=el/np.maximum(el0,1e-9)
    fn=np.cross(Cm[TC[:,1]]-Cm[TC[:,0]],Cm[TC[:,2]]-Cm[TC[:,0]])
    per=[max(0,-ss[lab0==k].min()*1000) for k in range(len(clusters))]
    return dict(depth=max(0,-ss.min()*1000), per=per, newly=int((clear0&(ss<-0.003)).sum()),
                smax=float(r.max()), smin=float(r.min()), flip=int((np.einsum('ij,ij->i',fn,fn0)<0).sum()),
                mv=float(np.linalg.norm(Cm-C0,axis=1).max()*1000))
def push(Cm, ctr, dr, amp, R):
    dist=np.linalg.norm(C0-ctr,axis=1)
    w=np.clip(1-(dist/R)**2,0,1)**2
    return Cm + w[:,None]*amp*dr[None]
t=time.time(); evaluate(C0); print('eval sec %.1f'%(time.time()-t),flush=True)
for ci,c in enumerate(clusters):
    print('cluster',ci+1,flush=True)
    for di,dr in enumerate(c['dirs']):
        for R in (0.03,0.05,0.08):
            row=[]
            for amp in (0.006,0.010,0.014,0.018,0.024,0.030):
                Cm=push(C0,c['ctr'],dr,amp,R)
                e=evaluate(Cm)
                row.append('%.0f:c%.2f/all%.2f/n%d/s%.2f/f%d'%(amp*1000,e['per'][ci],e['depth'],e['newly'],e['smax'],e['flip']))
            print('  dir%d %s R%.0f '%(di,np.round(dr,2),R*1000),' | '.join(row),flush=True)
