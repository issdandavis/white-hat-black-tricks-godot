import bpy, sys
import numpy as np
from collections import Counter, defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
print('FILE', bpy.data.filepath.split('/')[-1])
print('edges', len(me.edges), 'loose edges', sum(1 for e in me.edges if e.is_loose))
ec=Counter()
for p in me.polygons:
    for ek in p.edge_keys: ec[tuple(sorted(ek))]+=1
print('poly edge usage', Counter(ec.values()))
eset=set(tuple(sorted(e.vertices)) for e in me.edges)
print('poly edges not in edge list', sum(1 for k in ec if k not in eset))
notused=[tuple(sorted(e.vertices)) for e in me.edges if tuple(sorted(e.vertices)) not in ec]
print('edges not used by any polygon', len(notused))
used1=[k for k,c in ec.items() if c==1]
print('edges used by exactly 1 polygon', len(used1))
# wire edges?
print('edge attrs', [a.name for a in me.attributes])
