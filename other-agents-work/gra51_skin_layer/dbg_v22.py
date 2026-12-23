import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastsolve import outward_dirs, smooth_welded, adjacency_w
from solve7 import tri_translate_steps
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float).copy(); TC=D[c+'|tris']; C0=C.copy()
L=SkinLayer(V,T)
inv,CW,TWw=weld(C0,TC); nw=len(CW)
E=adjacency_w(TWw); deg=np.bincount(E[:,0],minlength=nw).astype(float); deg[deg==0]=1
SP=Samples(C0,TC,3); SPinv=inv[SP.vi]
gap=0.001; target=gap+0.0001
track=None
for it in range(8):
    P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
    od=outward_dirs(P,s,CP,N,N)
    if track is None: track=int(np.argmin(s))
    viol=s<gap-1e-5
    need=np.where(viol,target-s,0.0)
    st=tri_translate_steps(need,od,SP.ti,SPinv,len(TC),nw,0.0004)
    sm=smooth_welded(st.copy(),E,deg,2,0.4)
    st=np.where((np.linalg.norm(sm,axis=1)>=np.linalg.norm(st,axis=1))[:,None],sm,st)
    print(f'--- it {it}: tracked s {-s[track]*1000:.2f} exit dir {od[track].round(2)} closest face {fi[track]} deepest sample {np.argmin(s)} tri {SP.ti[np.argmin(s)]}')
    for cc in np.unique(SPinv[track]):
        tris=np.unique(SP.ti[(SPinv==cc).any(1)])
        out=[]
        for t2 in tris:
            jj=np.where((SP.ti==t2)&(need>0))[0]
            if len(jj)==0: continue
            k=jj[np.argmax(need[jj])]
            out.append((int(t2),round(float(need[k]*1000),2),od[k].round(2).tolist(), int(fi[k])))
        out.sort(key=lambda x:-x[1])
        print('  corner',cc,'step',np.round(st[cc]*1000,3),'incident:',out[:4])
    C=C+st[inv]
