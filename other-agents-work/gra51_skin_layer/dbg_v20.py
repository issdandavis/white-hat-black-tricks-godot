import numpy as np, sys
sys.path.insert(0,'.')
import solve8 as S8
from solve2 import Samples
from fastlayer import SkinLayer
from fastsolve import outward_dirs, smooth_welded
from solve7 import tri_translate_steps
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
c=sys.argv[1] if len(sys.argv)>1 else 'Jules_Hoodie'
C0=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
L=SkinLayer(V,T)
inv,CW,TWw=weld(C0,TC)
SP=Samples(C0,TC,3)
P0=SP.points(C0); s0,CP0,fi0,N0,d0=L.signed(P0,method='rim')
od0=outward_dirs(P0,s0,CP0,N0,N0)
gap=0.001; target=gap+0.0001
viol=s0<gap-1e-5
need=np.where(viol,target-s0,0.0)
SPinv=inv[SP.vi]
st=tri_translate_steps(need,od0,SP.ti,SPinv,len(TC),len(CW),0.0004)
# deepest sample
i=np.argmin(s0); t=SP.ti[i]
print('deepest sample',i,'tri',t,'s',s0[i]*1000,'dir',od0[i].round(3),'need mm',need[i]*1000)
corners=SPinv[i]
print('corner step mm',np.round(st[corners]*1000,3).tolist(), 'proj on dir', np.round(st[corners]@od0[i]*1000,3))
# sample displacement predicted
sd=np.einsum('k,kd->d',SP.bw[i],st[corners]); print('sample predicted move mm',np.round(sd*1000,3),'proj',round(float(sd@od0[i]*1000),3))
# which samples demand on this triangle
j=np.where(SP.ti==t)[0]
print('tri samples s',np.round(s0[j]*1000,2).tolist())
print('tri samples need',np.round(need[j]*1000,2).tolist())
print('tri samples dir',od0[j].round(2).tolist())
# for each corner of deepest triangle, list incident triangles and their max need + dir
for cc in corners:
    tris=np.where((SPinv==cc).any(1))[0]
    tt=np.unique(SP.ti[tris])
    out=[]
    for t2 in tt:
        jj=np.where((SP.ti==t2)&(need>0))[0]
        if len(jj)==0: continue
        k=jj[np.argmax(need[jj])]
        out.append((int(t2),round(need[k]*1000,2),od0[k].round(2).tolist()))
    print('corner',cc,'incident active tris (tri, need mm, dir):',out)
# overall: predicted progress of inside samples
S=st[SPinv]
pred=np.einsum('mk,mkd->md',SP.bw,S)
prog=np.einsum('ij,ij->i',pred,od0)
ins=s0<0
print('inside samples',ins.sum(),'predicted progress along own dir mm: mean',prog[ins].mean()*1000,'median',np.median(prog[ins])*1000,'negative',(prog[ins]<0).sum(), ' < 0.1mm', (prog[ins]<1e-4).sum())
print('step magnitude at welded verts: moved',(np.linalg.norm(st,axis=1)>1e-9).sum(),'max',np.linalg.norm(st,axis=1).max()*1000)
# after smoothing
from fastsolve import adjacency_w
E=adjacency_w(TWw); deg=np.bincount(E[:,0],minlength=len(CW)).astype(float); deg[deg==0]=1
sm=smooth_welded(st.copy(),E,deg,2,0.4)
st2=np.where((np.linalg.norm(sm,axis=1)>=np.linalg.norm(st,axis=1))[:,None],sm,st)
S=st2[SPinv]; pred=np.einsum('mk,mkd->md',SP.bw,S); prog=np.einsum('ij,ij->i',pred,od0)
print('after smoothing: inside predicted progress mean',prog[ins].mean()*1000,'median',np.median(prog[ins])*1000,'negative',(prog[ins]<0).sum())
sd=np.einsum('k,kd->d',SP.bw[i],st2[corners]); print('deepest sample predicted move after smoothing',np.round(sd*1000,3),'proj',round(float(sd@od0[i]*1000),3))
