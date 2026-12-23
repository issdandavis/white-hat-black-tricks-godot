import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer
from skinclip import weld
from solve11 import pair_through_shell
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
Z=np.load('data/snapcopy_v13_b.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; C1=Z[c+'_C']; TC=Z[c+'_TC']
SP=Samples(C1,TC,3)
P1=SP.points(C1); s1=L.signed(P1,method='rim')[0]
sv=L.signed(C1,method='rim')[0]
for t in np.unique(SP.ti[s1<-0.005]):
    el=[np.linalg.norm(C1[TC[t][a]]-C1[TC[t][(a+1)%3]])*1000 for a in range(3)]
    j=SP.ti==t
    print('tri',t,'deep %.2f'%(-s1[j].min()*1000),'corner s',np.round(sv[TC[t]]*1000,1),'edges mm',np.round(el,1))
# thickness now vs orig
inv,CW0,TW=weld(C0,TC)
# map welded
inv1,CW1,TW1=weld(C1,TC)
pr=pair_through_shell(CW0,TW)
m=pr!=np.arange(len(pr))
th0=np.linalg.norm(CW0[m]-CW0[pr[m]],axis=1)*1000
th1=np.linalg.norm(CW1[m]-CW1[pr[m]],axis=1)*1000
mv=np.linalg.norm(CW1-CW0,axis=1)*1000
near=mv>1
print('thickness orig pct',np.percentile(th0,[5,50,95]).round(2),'now pct',np.percentile(th1,[5,50,95]).round(2))
print('thickness now where moved>1mm pct',np.percentile(th1[near],[1,5,50,95,99]).round(2), 'n',near.sum())
print('ratio now/orig where moved pct',np.percentile((th1/np.maximum(th0,1e-6))[near],[1,5,50,95,99]).round(2))
