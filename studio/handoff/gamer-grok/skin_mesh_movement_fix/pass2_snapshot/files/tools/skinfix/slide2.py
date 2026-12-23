import json,sys,numpy as np
phs=['walk_full','walk_half_tilt','stop_walk','jog','sprint','skid','flick_back_turn','jog_curve','walk_curve','hard_reverse']
def slide(f):
    d=json.load(open(f)); tr=d['trace']; t=np.array([r[0] for r in tr]); ph=[r[3] for r in tr]; F=np.array([r[5] for r in tr])[:,2:4,:]
    g=[np.median([F[i,k,1] for i in range(len(tr)) if ph[i]=='idle']) for k in range(2)]
    o={}
    for p in phs:
        vs=[np.hypot(*((F[i,k,[0,2]]-F[i-1,k,[0,2]])/(t[i]-t[i-1]))) for i in range(1,len(tr)) if ph[i]==p and ph[i-1]==p for k in range(2) if F[i,k,1]<g[k]+0.015 and F[i-1,k,1]<g[k]+0.015]
        o[p]=(round(np.median(vs)*100,1) if vs else 0, round(np.percentile(vs,75)*100,1) if vs else 0)
    return o,d
for f in sys.argv[1:]:
    o,d=slide(f); print(f, {k:v[0] for k,v in o.items()}); print('  moves',d.get('moves')); print('  cam', {k:round(v['cam_step_cv'],3) for k,v in d['camera'].items()})
