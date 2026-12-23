"""dbg_v105: stretch diagnosis on v17 final; deepest samples; corner status."""
import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos
Z=np.load('data/solved_v17ref2.npz')
V=Z['V']; T=Z['T']; C=Z['Jules_Hoodie_C']; TC=Z['Jules_Hoodie_TC']
Z0=np.load('data/snap_v17ref2_it0.npz'); Cr=Z0['Jules_Hoodie_C']
L=SkinLayer(V,T)
print('final vs rest identical?', np.allclose(C,Cr), 'max move mm %.2f'%(np.linalg.norm(C-Cr,axis=1).max()*1000))
E=np.concatenate([TC[:,[0,1]],TC[:,[1,2]],TC[:,[2,0]]])
elr=np.linalg.norm(Cr[E[:,0]]-Cr[E[:,1]],axis=1); el=np.linalg.norm(C[E[:,0]]-C[E[:,1]],axis=1)
r=el/np.maximum(elr,1e-9)
print('stretch ratio pct',np.round(np.percentile(r,[0,0.1,1,50,99,99.9,100]),3))
bad=(r<0.6)|(r>1.6)
print('edges outside [0.6,1.6]:',bad.sum(),'of',len(r))
short=elr<0.002
print('edges shorter than 2 mm at rest:',short.sum(),' their ratio pct',np.round(np.percentile(r[short],[0,50,100]),3) if short.any() else None)
mv=np.linalg.norm(C-Cr,axis=1)
print('moved verts >0.1mm',(mv>1e-4).sum(),' move pct mm',np.round(np.percentile(mv*1000,[50,90,99,100]),2))
SP=Samples(C,TC,6); P=SP.points(C); s,CP,fi,N,d=L.signed(P,method='rim')
sv=L.signed(C,method='rim')[0]
print('final dense deepest %.2f vertex deepest %.2f'%(-s.min()*1000,-sv.min()*1000))
seen=[]
for j in np.argsort(s):
    if s[j]>-0.004: break
    if any(np.linalg.norm(P[j]-q)<0.010 for q in seen): continue
    seen.append(P[j])
    t=SP.ti[j]; cs=sv[TC[t]]
    print('  sample %.2f tri %d pos %s corner signed %s moved %s'%(s[j]*1000,t,P[j].round(3),np.round(cs*1000,2),np.round(mv[TC[t]]*1000,2)))
    if len(seen)>=6: break
inv,CW=weld_pos(Cr); pair=pair_through_shell(CW,inv[TC])
CWn=np.zeros_like(CW); CWn[inv]=C
th0=np.linalg.norm(CW-CW[pair],axis=1); th=np.linalg.norm(CWn-CWn[pair],axis=1)
pm=(pair!=np.arange(len(pair)))&(th0>0.0025)&(th0<0.0055)
print('shell thickness change max mm %.3f'%(np.abs(th[pm]-th0[pm]).max()*1000))
