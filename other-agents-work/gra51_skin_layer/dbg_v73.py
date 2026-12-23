import numpy as np
Z=np.load('data/snapcopy_v13_b.npz'); c='Jules_Hoodie'
C0=Z[c+'_C0']; TC=Z[c+'_TC']; O=Z[c+'_origTC']
def el(C,T):
    return np.concatenate([np.linalg.norm(C[T[:,a]]-C[T[:,(a+1)%3]],axis=1) for a in range(3)])*1000
print('orig edges pct',np.percentile(el(Z[c+'_origC'],O),[5,50,95,100]).round(1))
print('sub edges pct',np.percentile(el(C0,TC),[5,25,50,75,95,100]).round(1))
print('sub edges < 8mm frac',(el(C0,TC)<8).mean().round(3))
