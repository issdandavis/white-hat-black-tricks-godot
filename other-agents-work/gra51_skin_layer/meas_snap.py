import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos
for f in sys.argv[1:]:
  Z=np.load(f'data/{f}.npz')
  C0=Z['Jules_Hoodie_C0']; C=Z['Jules_Hoodie_C']; TC=Z['Jules_Hoodie_TC']
  L=SkinLayer(Z['V'],Z['T'])
  SP=Samples(C0,TC,6); s=L.signed(SP.points(C),method='rim')[0]; s0=L.signed(SP.points(C0),method='rim')[0]
  inv,CW0=weld_pos(C0); pair=pair_through_shell(CW0,inv[TC]); CW=np.zeros_like(CW0); CW[inv]=C
  th0=np.linalg.norm(CW0-CW0[pair],axis=1); th=np.linalg.norm(CW-CW[pair],axis=1)
  pm=(pair!=np.arange(len(pair)))&(th0>0.0025)&(th0<0.0055)
  E=np.concatenate([TC[:,[0,1]],TC[:,[1,2]],TC[:,[2,0]]]); r=np.linalg.norm(C[E[:,0]]-C[E[:,1]],axis=1)/np.maximum(np.linalg.norm(C0[E[:,0]]-C0[E[:,1]],axis=1),1e-9)
  fn0=np.cross(C0[TC[:,1]]-C0[TC[:,0]],C0[TC[:,2]]-C0[TC[:,0]]); fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]])
  mv=np.linalg.norm(C-C0,axis=1)*1000
  print('%-24s depth %.2f deep3 %d newly %d | thick change pct99 %.2f max %.2f | stretch [min max] %.3f %.3f | >1.6 %d | flipped %d | move max %.1f p99 %.1f'%(f,-s.min()*1000,(s<-.003).sum(),((s0>-.001)&(s<-.003)).sum(),np.percentile(np.abs(th-th0)[pm]*1000,99),np.abs(th-th0)[pm].max()*1000,r.min(),r.max(),(r>1.6).sum(),(np.einsum('ij,ij->i',fn,fn0)<0).sum(),mv.max(),np.percentile(mv,99)), flush=True)
