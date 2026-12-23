import json, numpy as np
D=json.load(open('tracking/hands_clean.json'))
names=D['names']; R=D['records']
X=np.array([[np.nan if v is None else v for v in r['feat']] for r in R],float)
idx={n:i for i,n in enumerate(names)}
print(len(R))
for fg in ['index','middle','ring','pinky']:
    a,b,c=[X[:,idx[f'{fg}_{j}']] for j in ['mcp_flex','pip_flex','dip_flex']]
    m=~np.isnan(a+b+c)
    print(fg,'corr mcp-pip',np.corrcoef(a[m],b[m])[0,1].round(2),'pip-dip',np.corrcoef(b[m],c[m])[0,1].round(2),'mcp-dip',np.corrcoef(a[m],c[m])[0,1].round(2))
# coupling across fingers pip
P=np.stack([X[:,idx[f'{fg}_pip_flex']] for fg in ['index','middle','ring','pinky']],1)
print('pip corr across fingers'); print(np.corrcoef(P.T).round(2))
cats=np.array([r['category'] for r in R])
for c in sorted(set(cats)):
    m=cats==c
    print(f"{c:14s} n={m.sum():5d} " + ' '.join(f"{fg[:3]}:{np.nanmedian(X[m,idx[fg+'_mcp_flex']]):.0f}/{np.nanmedian(X[m,idx[fg+'_pip_flex']]):.0f}/{np.nanmedian(X[m,idx[fg+'_dip_flex']]):.0f}" for fg in ['index','middle','ring','pinky']) + f" thumb mcp/ip {np.median(X[m,idx['thumb_mcp_flex']]):.0f}/{np.median(X[m,idx['thumb_ip_flex']]):.0f}")
