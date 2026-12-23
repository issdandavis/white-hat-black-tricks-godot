import sys, numpy as np
from glb import *
j,b=load(sys.argv[1])
print('meshes',len(j.get('meshes',[])),'skins',len(j.get('skins',[])),'nodes',len(j['nodes']),'anims',len(j.get('animations',[])))
for m in j.get('meshes',[]): print(' mesh',m.get('name'),[list(p['attributes'].keys()) for p in m['primitives']], 'targets',len(m['primitives'][0].get('targets',[])))
for an in j.get('animations',[]):
    nm=an.get('name')
    ch=an['channels']
    fb=[c for c in ch if any(k in j['nodes'][c['target']['node']].get('name','') for k in ('index_0','thumb_0'))]
    t=[acc(j,b,an['samplers'][c['sampler']]['input'])[:,0] for c in ch[:1]]
    print(f" {nm}: channels {len(ch)} finger {len(fb)} frames {len(t[0]) if t else 0} dur {t[0][-1] if t else 0:.2f}")
