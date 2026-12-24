import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=list(me.shape_keys.key_blocks)
print('DG keys active', [(k.name,k.value) for k in kb[1:] if abs(k.value)>1e-5], 'ref', me.shape_keys.reference_key.name)
B=np.array([tuple(k.co) for k in kb[0].data])
dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg)
E=np.array([tuple(v.co) for v in ev.data.vertices])
print('DG eval vs basis max mm', round(np.linalg.norm(E-B,axis=1).max()*1000,2) if len(E)==len(B) else ('count',len(E),len(B)))
# per finger ring: find vertices near index finger, look at duplicates / overlapping
W=bone_weights(body)
hv=hand_vert_indices(me)
print('DG hand verts', len(hv))
# check for coincident positions among hand verts (overlapping shells)
from mathutils.kdtree import KDTree
