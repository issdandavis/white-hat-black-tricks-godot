"""dbg_v106: replay solve16 displacement proposal from v17 final and report which edges break stretch."""
import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos, FastSigned
Z=np.load('data/solved_v17ref2.npz')
V=Z['V']; T=Z['T']; C=Z['Jules_Hoodie_C']; TC=Z['Jules_Hoodie_TC']
Cr=np.load('data/snap_v17ref2_it0.npz')['Jules_Hoodie_C']
L=SkinLayer(V,T); FS=FastSigned(L,V,band=0.08)
inv,CW0=weld_pos(Cr); TW=inv[TC]
pair=pair_through_shell(CW0,TW)
rep=np.arange(len(CW0))
for a in range(len(CW0)):
    b=pair[a]
    if rep[a]!=rep[b]:
        rb=rep[b]; rep[rep==rb]=rep[a]
Ea=np.concatenate([TW[:,[0,1]],TW[:,[1,2]],TW[:,[2,0]]]); Ea=np.unique(np.concatenate([Ea,Ea[:,::-1]]),axis=0)
deg=np.bincount(Ea[:,0],minlength=len(CW0)).astype(float); deg[deg==0]=1
SP=Samples(C,TC,6); P=SP.points(C); s,CP,m=FS(P)
gap=0.001
viol=np.where(s<gap)[0]
ex=CP[viol]-P[viol]; n=np.linalg.norm(ex,axis=1); out=s[viol]>=0; ex[out]=-ex[out]
d=ex/np.maximum(n,1e-12)[:,None]
E=np.concatenate([TC[:,[0,1]],TC[:,[1,2]],TC[:,[2,0]]])
elr=np.linalg.norm(Cr[E[:,0]]-Cr[E[:,1]],axis=1)
for step_max in (0.0015, 0.000375, 0.0001875):
    need=np.minimum(gap-s[viol],step_max*2)
    bw=SP.bw[viol]
    disp=np.zeros_like(C); wsum=np.zeros(len(C))
    for k in range(3):
        np.add.at(disp,SP.vi[viol][:,k],bw[:,k:k+1]*d*need[:,None]); np.add.at(wsum,SP.vi[viol][:,k],bw[:,k]**2)
    vtx=disp/np.maximum(wsum,1e-9)[:,None]
    DW=np.zeros_like(CW0); DW[inv]=vtx
    for _ in range(4):
        avg=np.zeros_like(DW); np.add.at(avg,Ea[:,0],DW[Ea[:,1]]); avg/=deg[:,None]
        DW=0.5*DW+0.5*avg
    g=np.zeros((rep.max()+1,3)); cnt=np.zeros(rep.max()+1)
    np.add.at(g,rep,DW); np.add.at(cnt,rep,1)
    DW=(g/np.maximum(cnt,1)[:,None])[rep]
    ln=np.linalg.norm(DW,axis=1); sc=np.minimum(1.0,step_max/np.maximum(ln,1e-12)); DW=DW*sc[:,None]
    for frac in (1.0,0.5,0.25):
        Cn=C+(DW*frac)[inv]
        el=np.linalg.norm(Cn[E[:,0]]-Cn[E[:,1]],axis=1); r=el/np.maximum(elr,1e-9)
        bad=(r<0.6)|(r>1.6)
        print('step_max %.3f mm frac'%(step_max*1000),frac,'proposed max disp mm %.3f'%(np.linalg.norm(DW*frac,axis=1).max()*1000),'edges outside stretch',int(bad.sum()), 'ratio min %.3f max %.3f'%(r.min(),r.max()), flush=True)
        if bad.any():
            print('   rest len of bad edges mm',np.round(np.percentile(elr[bad]*1000,[0,25,50,75,100]),2))
            dd=np.linalg.norm((Cn[E[:,0]]-C[E[:,0]])-(Cn[E[:,1]]-C[E[:,1]]),axis=1)*1000
            print('   relative displacement across bad edges mm',np.round(np.percentile(dd[bad],[0,50,100]),2))
