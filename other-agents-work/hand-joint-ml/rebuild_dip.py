import json, numpy as np
from features4 import feats
from angles import NAMES, FINGERS
D=json.load(open('tracking/hands_clean.json'))
R=D['records']; names=D['names']; idx={n:i for i,n in enumerate(names)}
for r in R:
    f,_=feats(r['world'], r['handedness'])
    old=[]
    for fg in FINGERS:
        j=idx[fg+'_dip_flex']; old.append(r['feat'][j])
        pip=f[fg+'_pip_flex']; pl=f[fg+'_dip_plane']
        if pip>=25 and not np.isnan(pl):
            r['feat'][j]=round(float(pl),2)
        # else keep palm-plane signed DIP (finger-plane axis is unstable when PIP ~ straight)
    r['dip_signed_old']=old
D['dip_method']='DIP flexion = bend of distal phalanx in the plane formed by the proximal and intermediate phalanges when PIP flexion >= 25 deg; otherwise the palm-plane signed angle (previous method).'
json.dump(D, open('tracking/hands_clean.json','w'))
X=np.array([[np.nan if v is None else v for v in r['feat']] for r in R],float)
for fg in FINGERS:
    pip=X[:,idx[fg+'_pip_flex']]; dip=X[:,idx[fg+'_dip_flex']]
    bins=[-40,0,20,40,60,80,130]
    print(fg, 'corr pip-dip', np.corrcoef(pip,dip)[0,1].round(2), [(bins[i], int(((pip>=bins[i])&(pip<bins[i+1])).sum()), round(float(np.median(dip[(pip>=bins[i])&(pip<bins[i+1])])),1)) for i in range(len(bins)-1)])
