import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data
kb=list(me.shape_keys.key_blocks[0].data)
CO=np.array([tuple(k.co) for k in kb])
NB={} 
for e in me.edges:
    a,b=e.vertices
    NB.setdefault(a,[]).append(b); NB.setdefault(b,[]).append(a)
W=bone_weights(body)
for i in [int(x) for x in sys.argv[sys.argv.index('--')+1:]]:
    print('D2 vert',i,np.round(CO[i],4),'ncount',len(NB[i]), 'groups', {k:round(v,2) for k,v in W[i].items() if v>0.05})
    for j in NB[i]:
        print('D2   nb',j,np.round(CO[j],4),'dist mm',round(np.linalg.norm(CO[j]-CO[i])*1000,2), {k:round(v,2) for k,v in W[j].items() if v>0.05})
    # coincident verts
    d=np.linalg.norm(CO-CO[i],axis=1)
    print('D2   coincident', [int(k) for k in np.where(d<0.0003)[0]])
