import re
from collections import defaultdict
agg=defaultdict(lambda:[1e9]*3+[-1e9]*3+[0])
rx=re.compile(r"pos=\(([^)]*)\) size=\(([^)]*)\)")
for line in open('probe_scene.txt'):
    if not line.startswith('MESH '): continue
    m=rx.search(line)
    if not m: continue
    path=line[5:].split(' '+chr(124)+' ')[0]
    parts=path.split('/')
    key='/'.join(parts[0:2]) if len(parts)>1 else path
    if len(parts)>2 and parts[1] in ('SkateparkCoastalEnv','SkateparkNpcCast'):
        key='/'.join(parts[0:3])
    if 'HarborEndProps' in parts or 'TimberSeawall' in parts:
        key='/'.join(parts[0:4])
    p=[float(x) for x in m.group(1).split(',')]
    s=[float(x) for x in m.group(2).split(',')]
    a=agg[key]
    for i in range(3):
        a[i]=min(a[i],p[i]); a[3+i]=max(a[3+i],p[i]+s[i])
    a[6]+=1
for k,a in sorted(agg.items()):
    if k.startswith('Player/'): continue
    print(f"{k:66s} min=({a[0]:6.1f},{a[1]:5.1f},{a[2]:6.1f}) max=({a[3]:6.1f},{a[4]:5.1f},{a[5]:6.1f}) n={a[6]}")
