"""combo_v21: save cluster-4 clearing pushes and combine per-cluster sideways pushes.
Weight uses ORIGINAL vertex positions (as in sidepush_v19b), added onto the start cloth."""
import numpy as np, sys, itertools, json
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos
from scipy.cluster.hierarchy import fcluster, linkage
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
C0=D['Jules_Hoodie|idle'][54].astype(float); TC=D['Jules_Hoodie|tris']
S16=np.load('data/snapcopy_v16_final.npz'); C16=S16['Jules_Hoodie_C']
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
print('centers',np.round(ctrs,3).tolist(),flush=True)
for i in range(4):
    for j in range(i+1,4):
        print('dist c%d-c%d %.1f mm'%(i+1,j+1,np.linalg.norm(ctrs[i]-ctrs[j])*1000))
s0=s; clear0=s0>-0.001
lab=np.argmin(np.linalg.norm(P[:,None,:]-ctrs[None],axis=2),axis=1)
inv,CW0=weld_pos(C0); pair=pair_through_shell(CW0,inv[TC])
th0=np.linalg.norm(CW0-CW0[pair],axis=1)
pm=(pair!=np.arange(len(pair)))&(th0>0.0025)&(th0<0.0055)
E=np.concatenate([TC[:,[0,1]],TC[:,[1,2]],TC[:,[2,0]]])
el0=np.linalg.norm(C0[E[:,0]]-C0[E[:,1]],axis=1)
fn0=np.cross(C0[TC[:,1]]-C0[TC[:,0]],C0[TC[:,2]]-C0[TC[:,0]])
def metrics(C):
    ss=L.signed(SP.points(C),method='rim')[0]
    CW=np.zeros_like(CW0); CW[inv]=C
    th=np.linalg.norm(CW-CW[pair],axis=1)
    r=np.linalg.norm(C[E[:,0]]-C[E[:,1]],axis=1)/np.maximum(el0,1e-9)
    fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]])
    per=[round(max(0,-ss[(lab==k)].min()*1000),2) for k in range(4)]
    return dict(depth=round(max(0,-ss.min()*1000),2), per=per, deep3=int((ss<-0.003).sum()), newly=int((clear0&(ss<-0.003)).sum()),
        smin=round(float(r.min()),3), smax=round(float(r.max()),3), flip=int((np.einsum('ij,ij->i',fn,fn0)<0).sum()),
        th=round(float(np.abs(th-th0)[pm].max()*1000),3), mv=round(float(np.linalg.norm(C-C0,axis=1).max()*1000),2))
def weight(ci,R):
    dist=np.linalg.norm(C0-clusters[ci]['ctr'],axis=1)
    return np.clip(1-(dist/R)**2,0,1)**2
def apply(Cstart, pushes):
    C=Cstart.copy()
    for ci,di,R,amp in pushes:
        C=C+weight(ci,R)[:,None]*amp*clusters[ci]['dirs'][di][None]
    return C
def save(name,C):
    np.savez(f'data/{name}.npz', V0=S16['V0'], V=V, T=T, Jules_Hoodie_C0=C0, Jules_Hoodie_C=C, Jules_Hoodie_TC=TC)
mode=sys.argv[1]
if mode=='c4':
    for R,amp in [(0.08,0.014),(0.08,0.018),(0.08,0.024),(0.08,0.030),(0.05,0.018),(0.05,0.024),(0.05,0.030)]:
        C=apply(C0,[(3,1,R,amp)])
        nm='snap_c4_R%d_a%d'%(R*1000,amp*1000); save(nm,C)
        print(nm, json.dumps(metrics(C)), flush=True)
if mode=='combo':
    # variants: (cluster index, dir, R, amp)
    best_any={0:(0,0,0.08,0.024), 1:(1,3,0.03,0.014), 2:(2,1,0.03,0.030), 3:(3,1,0.08,0.014)}
    # cluster2 best local: dir3 [-0.11 0.97 -0.2] R30 amp14 c7.43 n19 ; check
    guarded={0:(0,0,0.03,0.010), 3:(3,1,0.08,0.014)}  # clusters 1 and 4 only have n0 variants; c2, c3 none
    sets={
      'best_any_all4': list(best_any.values()),
      'guarded_c1_c4': list(guarded.values()),
      'guarded_c4_only':[guarded[3]],
      'guarded_c1_only':[guarded[0]],
      'best_any_no_c4':[best_any[0],best_any[1],best_any[2]],
    }
    # guarded combos plus small pushes on c2/c3 (smallest newly deep)
    for start_name,CS in (('orig',C0),('v16',C16)):
        print('START',start_name,json.dumps(metrics(CS)),flush=True)
        for nm,ps in sets.items():
            C=apply(CS,ps)
            out='snap_combo_%s_%s'%(start_name,nm); save(out,C)
            print(out, json.dumps(metrics(C)), flush=True)
