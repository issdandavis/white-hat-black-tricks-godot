import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from fastsolve import outward_dirs, smooth_welded, adjacency_w
from solve7 import tri_translate_steps
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
c=sys.argv[1] if len(sys.argv)>1 else 'Jules_Hoodie'
mode=sys.argv[2] if len(sys.argv)>2 else 'v8'
NIT=int(sys.argv[3]) if len(sys.argv)>3 else 12
C=D[c+'|idle'][54].astype(float).copy(); TC=D[c+'|tris']; C0=C.copy()
L=SkinLayer(V,T)
inv,CW,TWw=weld(C0,TC); nw=len(CW)
E=adjacency_w(TWw); deg=np.bincount(E[:,0],minlength=nw).astype(float); deg[deg==0]=1
SP=Samples(C0,TC,3); SPinv=inv[SP.vi]
gap=0.001; target=gap+0.0001
P0=SP.points(C0); i0=None
for it in range(NIT):
    P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
    od=outward_dirs(P,s,CP,N,N)
    if i0 is None: i0=int(np.argmin(s)); track=i0
    viol=s<gap-1e-5
    need=np.where(viol,target-s,0.0)
    if mode=='v8':
        st=tri_translate_steps(need,od,SP.ti,SPinv,len(TC),nw,0.0004)
        sm=smooth_welded(st.copy(),E,deg,2,0.4)
        st=np.where((np.linalg.norm(sm,axis=1)>=np.linalg.norm(st,axis=1))[:,None],sm,st)
    Cn=C+st[inv]
    Pn=SP.points(Cn); sn=L.signed(Pn,method='rim')[0]
    # tracked sample
    tr=SP.vi[track]; bwt=SP.bw[track]
    stm=np.einsum('k,kd->d',bwt,st[SPinv[track]])
    prog=(Pn[track]-P[track])@od[track]
    ins=s<0
    S=st[SPinv]; pred=np.einsum('mk,mkd->md',SP.bw,S); pr_=np.einsum('ij,ij->i',pred,od)
    print(f'it {it}: deepest now {-s.min()*1000:.2f} | tracked s {-s[track]*1000:.2f} -> {-sn[track]*1000:.2f} | tracked step mm {np.linalg.norm(stm)*1000:.3f} along its exit {prog*1000:.3f} | inside {ins.sum()} mean progress {pr_[ins].mean()*1000:.3f} neg {(pr_[ins]<0).sum()} | moved verts {(np.linalg.norm(st,axis=1)>1e-9).sum()}',flush=True)
    # direction of tracked sample's exit now vs initial
    C=Cn
