import json, numpy as np
from angles import unit
D=json.load(open('tracking/hands_clean.json'))
names=D['names']; R=D['records']
X=np.array([[np.nan if v is None else v for v in r['feat']] for r in R],float)
idx={n:i for i,n in enumerate(names)}
FG={'index':[5,6,7,8],'middle':[9,10,11,12],'ring':[13,14,15,16],'pinky':[17,18,19,20]}
def unsigned(P,ids):
    m,p,d,t=[P[i] for i in ids]
    return [unit(p-m),unit(d-p),unit(t-d),unit(m-P[0])]
U={fg:{'mcp':[],'pip':[],'dip':[]} for fg in FG}
for r in R:
    P=np.array(r['world'])
    for fg,ids in FG.items():
        prox,inter,dist,meta=unsigned(P,ids)
        U[fg]['pip'].append(np.degrees(np.arccos(np.clip(prox@inter,-1,1))))
        U[fg]['dip'].append(np.degrees(np.arccos(np.clip(inter@dist,-1,1))))
        U[fg]['mcp'].append(np.degrees(np.arccos(np.clip(meta@prox,-1,1))))
for fg in FG:
    pip=np.array(U[fg]['pip']); dip=np.array(U[fg]['dip']); mcp=np.array(U[fg]['mcp'])
    sp=X[:,idx[fg+'_pip_flex']]; sd=X[:,idx[fg+'_dip_flex']]
    print(fg,'unsigned corr pip-dip',np.corrcoef(pip,dip)[0,1].round(2),'| signed corr',np.corrcoef(sp,sd)[0,1].round(2), '| signed pip vs unsigned pip corr', np.corrcoef(sp,pip)[0,1].round(2), 'signed dip vs unsigned dip', np.corrcoef(sd,dip)[0,1].round(2))
    bins=[0,20,40,60,80,120]
    print('   PIP bin -> median unsigned DIP / median signed DIP:', [(bins[i],bins[i+1], round(float(np.median(dip[(pip>=bins[i])&(pip<bins[i+1])])),1) if ((pip>=bins[i])&(pip<bins[i+1])).any() else None, round(float(np.median(sd[(pip>=bins[i])&(pip<bins[i+1])])),1) if ((pip>=bins[i])&(pip<bins[i+1])).any() else None, int(((pip>=bins[i])&(pip<bins[i+1])).sum())) for i in range(len(bins)-1)])
