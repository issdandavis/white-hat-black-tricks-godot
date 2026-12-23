import json, numpy as np, collections
from features3 import feats
from features2 import bone_ratio_min
from angles import NAMES, FINGERS
d=json.load(open('tracking/detections_raw.json'))
idx={n:i for i,n in enumerate(NAMES)}
F=[];REL=[]
for x in d:
    f,rel=feats(x['world'],x['handedness']); F.append([f[n] for n in NAMES]); REL.append([rel[n] for n in FINGERS])
F=np.array(F); REL=np.array(REL)
sc=np.array([x['score'] for x in d]); bm=np.array([bone_ratio_min(x['world']) for x in d])
pipdip=[idx[f'{f}_{j}'] for f in FINGERS for j in ['pip_flex','dip_flex']]
mcp=[idx[f'{f}_mcp_flex'] for f in FINGERS]
LIM={'pipdip':(-35,125),'mcp':(-40,110)}
reasons=[]
for k in range(len(d)):
    if sc[k]<0.8: reasons.append('low_handedness_score'); continue
    if bm[k]<0.08: reasons.append('implausible_bone_lengths'); continue
    if ((F[k,pipdip]<LIM['pipdip'][0])|(F[k,pipdip]>LIM['pipdip'][1])).any(): reasons.append('pip_dip_out_of_range'); continue
    if ((F[k,mcp]<LIM['mcp'][0])|(F[k,mcp]>LIM['mcp'][1])).any(): reasons.append('mcp_out_of_range'); continue
    reasons.append('kept')
reasons=np.array(reasons)
keep=reasons=='kept'
print(collections.Counter(reasons))
print('kept',keep.sum(),'frames',len(set(d[k]['frame'] for k in np.where(keep)[0])))
print(collections.Counter(d[k]['category'] for k in np.where(keep)[0]))
# spread reliability -> NaN when unreliable
S=F.copy()
for j,fg in enumerate(FINGERS):
    c=idx[fg+'_spread']; S[REL[:,j]<0.5, c]=np.nan
    print(fg,'spread unreliable frac among kept', np.isnan(S[keep,c]).mean().round(3))
# temporal consistency within video+handedness track: reject isolated spikes
order=sorted(np.where(keep)[0], key=lambda k:(d[k]['video'], d[k]['handedness'], d[k]['t']))
flexcols=[idx[f'{f}_{j}'] for f in FINGERS for j in ['mcp_flex','pip_flex','dip_flex']]
spike=set()
groups=collections.defaultdict(list)
for k in order: groups[(d[k]['video'],d[k]['handedness'])].append(k)
for g,ks in groups.items():
    for a in range(1,len(ks)-1):
        k0,k1,k2=ks[a-1],ks[a],ks[a+1]
        if d[k1]['t']-d[k0]['t']>0.5 or d[k2]['t']-d[k1]['t']>0.5: continue
        mid=(F[k0,flexcols]+F[k2,flexcols])/2
        if np.abs(F[k1,flexcols]-mid).max()>50 and np.abs(F[k0,flexcols]-F[k2,flexcols]).max()<25:
            spike.add(k1)
print('temporal spikes',len(spike))
for k in spike: keep[k]=False; reasons[k]='temporal_spike'
print('final kept',keep.sum(),'frames',len(set(d[k]['frame'] for k in np.where(keep)[0])))
print(collections.Counter(d[k]['category'] for k in np.where(keep)[0]))
recs=[]
for k in np.where(keep)[0]:
    x=d[k]
    recs.append(dict(frame=x['frame'], video=x['video'], category=x['category'], t=x['t'], handedness=x['handedness'], score=x['score'],
        feat=[None if np.isnan(v) else round(float(v),2) for v in S[k]], lm=x['lm'], world=x['world']))
json.dump(dict(names=NAMES, records=recs, filter_counts=dict(collections.Counter(reasons)), limits=LIM), open('tracking/hands_clean.json','w'))
np.save('tracking/F_all3.npy',S)
