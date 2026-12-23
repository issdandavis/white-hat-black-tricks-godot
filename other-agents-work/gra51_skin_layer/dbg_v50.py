import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
Z=np.load('data/dbg_v49.npz'); C=Z['C']; C1=Z['C1']; TC=Z['TC']
inv,CW,TW=weld(C,TC)
mv=(C1-C)[np.unique(np.arange(len(C)))]
mvw=np.zeros((len(CW),3)); mvw[inv]=C1-C
ln=np.linalg.norm(mvw,axis=1)*1000
print('welded',len(CW),'moved>0.01mm',(ln>0.01).sum(),'>0.5',(ln>0.5).sum(),'>1.0',(ln>1.0).sum(),'max',ln.max())
print('percentiles of moved',np.percentile(ln[ln>0.01],[10,50,90,100]).round(2))
# how much of the target is reached: target magnitudes unknown
