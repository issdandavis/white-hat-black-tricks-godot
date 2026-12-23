"""dbg_v104: sampling comparison on refined rest mesh (it0) vs original n_edge 6; edge lengths of refined region."""
import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
Z=np.load('data/snap_v17ref2_it0.npz')
V=Z['V']; T=Z['T']; C=Z['Jules_Hoodie_C']; TC=Z['Jules_Hoodie_TC']; C0=Z['Jules_Hoodie_C0'];
L=SkinLayer(V,T)
D=np.load('data/jules_anim.npz'); TC0=D['Jules_Hoodie|tris']
for ne in (3,6,9):
    SP=Samples(C0,TC0,ne); s=L.signed(SP.points(C0),method='rim')[0]
    print('original mesh n_edge',ne,'samples',len(s),'deepest %.3f'%(-s.min()*1000))
for ne in (2,3,4,6):
    SP=Samples(C,TC,ne); s=L.signed(SP.points(C),method='rim')[0]
    print('refined rest n_edge',ne,'samples',len(s),'deepest %.3f'%(-s.min()*1000))
E=np.concatenate([TC[:,[0,1]],TC[:,[1,2]],TC[:,[2,0]]])
el=np.linalg.norm(C[E[:,0]]-C[E[:,1]],axis=1)*1000
print('refined edge length pct',np.round(np.percentile(el,[0,1,5,25,50,95,100]),2))
