import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data
print('DA attrs', [(a.name, a.domain, a.data_type) for a in me.attributes])
print('DA uv', [u.name for u in me.uv_layers], 'mats', [m.name for m in me.materials])
hv=set(hand_vert_indices(me))
from collections import Counter
print('DA mat faces hand', Counter(p.material_index for p in me.polygons if p.vertices[0] in hv))
for m in me.materials:
    if m and m.use_nodes:
        print('DA mat', m.name, [(n.type, getattr(getattr(n,'image',None),'name',None)) for n in m.node_tree.nodes])
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':
                print('DA base', tuple(round(x,3) for x in n.inputs['Base Color'].default_value), 'rough', n.inputs['Roughness'].default_value)
