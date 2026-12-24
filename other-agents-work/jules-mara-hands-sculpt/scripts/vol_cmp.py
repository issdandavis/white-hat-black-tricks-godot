import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data
print('VC shape_keys', [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else None)
kb=me.shape_keys.key_blocks[0]
CO=np.array([tuple(k.co) for k in kb.data]); EV=np.array([tuple(v.co) for v in me.vertices])
print('VC basis vs evaluated max diff', np.abs(CO-EV).max())
for side in 'lr':
    for f in FINGERS:
        mem=[i for i in range(len(CO)) ]
