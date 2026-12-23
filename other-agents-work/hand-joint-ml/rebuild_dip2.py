import json, numpy as np
from features4 import feats
from angles import NAMES, FINGERS
FL=list(FINGERS)
D=json.load(open('tracking/hands_clean.json'))
R=D['records']; names=D['names']; idx={n:i for i,n in enumerate(names)}
for r in R:
    f,_=feats(r['world'], r['handedness'])
    for i,fg in enumerate(FL):
        j=idx[fg+'_dip_flex']
        s=r['dip_signed_old'][i]; pl=f[fg+'_dip_plane']; pip=f[fg+'_pip_flex']
        if s is None: continue
        w=float(np.clip((pip-30.0)/30.0,0,1))
        if pl is None or np.isnan(pl): w=0.0
        r['feat'][j]=round(float((1-w)*s + w*pl),2)
D['dip_method']=('DIP flexion blends two estimates by PIP flexion: the palm-plane signed angle (reliable when the finger is nearly straight, '
  'but it collapses toward 0 once the PIP passes ~60 deg) and the bend measured in the plane formed by the proximal and intermediate phalanges '
  '(reliable when the PIP is bent, unstable when nearly straight). weight = clip((PIP-30)/30, 0, 1) on the finger-plane estimate.')
json.dump(D, open('tracking/hands_clean.json','w'))
X=np.array([[np.nan if v is None else v for v in r['feat']] for r in R],float)
for fg in FL:
    pip=X[:,idx[fg+'_pip_flex']]; dip=X[:,idx[fg+'_dip_flex']]
    row=[]
    for b in range(-10,80,10):
        m=(PIP>=b)&(PIP<b+10) if False else (pip>=b)&(pip<b+10)
        row.append((b, round(float(np.median(dip[m])),1)))
    print(fg,'corr',np.corrcoef(pip,dip)[0,1].round(2),row)
