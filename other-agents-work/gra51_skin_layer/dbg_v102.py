import numpy as np, sys
sys.path.insert(0,'.')
from fastlayer import SkinLayer
from solve2 import Samples
for f in ['data/dbg_v99_both_d4_R25.npz','data/dbg_v101_both_d6_R25.npz']:
    Z=np.load(f); c='Jules_Hoodie'
    L=SkinLayer(Z['V'],Z['T'])
    C=Z[c+'_C']; TC=Z[c+'_TC']
    SP=Samples(C,TC,6); P=SP.points(C)
    s,CP,fi,N,d=L.signed(P,method='rim')
    sv=L.signed(C,method='rim')[0]
    print(f,'dense deepest %.2f'%(-s.min()*1000),'vertex deepest %.2f'%(-sv.min()*1000),'inside samples',(s<0).sum(),'>3mm',(s<-0.003).sum(),'>1mm',(s<-0.001).sum())
    seen=[]
    for j in np.argsort(s):
        if s[j]>-0.003: break
        if any(np.linalg.norm(P[j]-q)<0.012 for q in seen): continue
        seen.append(P[j])
        print('   spot %.2f tri %d pos %s'%( -s[j]*1000, SP.ti[j], P[j].round(3)))
