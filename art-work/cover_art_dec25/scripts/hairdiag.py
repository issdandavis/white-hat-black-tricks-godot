import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
cu = ob.data
r = cu.attributes.get('radius')
vals = np.zeros(len(cu.points))
if r: r.data.foreach_get('value', vals)
print('radius attr', r, 'min', vals.min(), 'max', vals.max(), 'mean', vals.mean())
print('mats', [m.name for m in cu.materials], 'obj mats', [s.material.name if s.material else None for s in ob.material_slots])
print('surface', cu.surface)
for m in cu.materials:
    for n in m.node_tree.nodes:
        if n.type=='BSDF_HAIR_PRINCIPLED':
            print('param', n.parametrization, 'color', tuple(n.inputs['Color'].default_value))
dg = bpy.context.evaluated_depsgraph_get()
eo = ob.evaluated_get(dg)
print('eval type', eo.type, getattr(eo.data, 'materials', None))
try:
    print('eval radius', eo.data.attributes.get('radius'))
except Exception as e: print(e)
print('cycles curve shape', bpy.context.scene.cycles_curves.shape if hasattr(bpy.context.scene,'cycles_curves') else None)
