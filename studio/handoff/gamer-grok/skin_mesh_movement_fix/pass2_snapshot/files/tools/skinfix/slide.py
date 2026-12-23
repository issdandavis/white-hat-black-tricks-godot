import json,numpy as np
R={}
for v in ['before','after']:
    d=json.load(open(f'/tmp/sf/loco_{v}.json')); tr=d['trace']
    t=np.array([r[0] for r in tr]); ph=[r[3] for r in tr]
    F=np.array([r[5] for r in tr])[:,2:4,:]; low=F[:,:,1].min(1)
    out={}
    for p in dict.fromkeys(ph):
        idx=[i for i in range(1,len(tr)) if ph[i]==p and ph[i-1]==p]
        thr=np.percentile(low[idx],10)+0.015
        vs=[np.hypot(*(F[i,k,[0,2]]-F[i-1,k,[0,2]]))/(t[i]-t[i-1]) for i in idx for k in [int(F[i,1,1]<F[i,0,1])] if F[i,k,1]<thr and F[i-1,k,1]<thr]
        if vs: out[p]=(np.median(vs)*100, np.percentile(vs,90)*100, len(vs))
    R[v]=out
for p in R['after']:
    b=R['before'].get(p,(0,0,0)); a=R['after'][p]
    print(f'{p:16s} before {b[0]:6.1f} (p90 {b[1]:6.1f})   after {a[0]:6.1f} (p90 {a[1]:6.1f}) cm/s')
