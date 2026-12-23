import json, numpy as np, collections
from angles import *
d=json.load(open('tracking/detections_raw.json'))
A=np.load('tracking/A_raw.npy')
idx={n:i for i,n in enumerate(NAMES)}
flex=[idx[f'{f}_{j}'] for f in FINGERS for j in ['mcp_flex','pip_flex','dip_flex']]
pipdip=[idx[f'{f}_{j}'] for f in FINGERS for j in ['pip_flex','dip_flex']]
reasons=collections.Counter()
keep=[]
for k,x in enumerate(d):
    why=None
    if x['score']<0.8: why='low_handedness_score'
    elif not bone_ok(x['world']): why='implausible_bone_lengths'
    elif (A[k,pipdip]<-20).any() or (A[k,pipdip]>125).any(): why='pip_dip_out_of_range'
    elif (A[k,flex]<-35).any() or (A[k,flex]>115).any(): why='mcp_out_of_range'
    elif np.abs(A[k,[idx[f'{f}_spread'] for f in FINGERS]]).max()>60: why='spread_out_of_range'
    if why: reasons[why]+=1
    else: keep.append(k)
print('total',len(d),'kept',len(keep),dict(reasons))
K=[d[k] for k in keep]
print('frames with kept hand', len(set(x['frame'] for x in K)))
print(collections.Counter(x['category'] for x in K))
print(collections.Counter(x['video'] for x in K))
json.dump(dict(keep_idx=keep, reasons=reasons), open('tracking/filter_result.json','w'))
np.save('tracking/A_kept.npy', A[keep])
