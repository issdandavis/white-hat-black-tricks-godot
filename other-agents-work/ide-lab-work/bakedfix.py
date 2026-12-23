import json
p='ide_lab_catalog.gd'
L=open(p).read().split('\n')
for i,l in enumerate(L):
    for name,n in (('const BAKED_LAST_BUS_MAIL := ',6),('const BAKED_LAST_BUS_HINTS := ',5)):
        if l.startswith(name):
            v=json.loads(l[len(name):])[:n]
            L[i]=name+json.dumps(v)
            print(name, len(v))
open(p,'w').write('\n'.join(L))
