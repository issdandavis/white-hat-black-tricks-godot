import json,struct,sys
import numpy as np
exec(open('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts/capgeom.py').read().split('for p in sys.argv')[0])
p=sys.argv[1]
j,bin_=load(p)
for n in j['nodes']:
    nm=n.get('name','')
    if nm in ('Jules_CapBrim','Jules_Cap'):
        m=j['meshes'][n['mesh']]
        P=np.concatenate([acc(j,bin_,pr['attributes']['POSITION']) for pr in m['primitives']])
        print(nm, 'node', {k:n[k] for k in ('translation','rotation','scale','matrix') if k in n})
        # angle around vertical axis y, center of crown
        c=P.mean(0)
        ang=np.degrees(np.arctan2(P[:,0]-c[0], P[:,2]-c[2]))
        rad=np.hypot(P[:,0]-c[0], P[:,2]-c[2])
        for a0 in range(-180,180,30):
            sel=(ang>=a0)&(ang<a0+30)
            if sel.any():
                print('  ang',a0,a0+30,'n',int(sel.sum()),'rmax',round(float(rad[sel].max()),4),'ymin',round(float(P[sel,1].min()),4),'ymax',round(float(P[sel,1].max()),4))
