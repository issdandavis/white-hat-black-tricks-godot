import sys
import bpy
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    eo = o.evaluated_get(dg); me = eo.to_mesh()
    V = np.array([tuple(eo.matrix_world @ v.co) for v in me.vertices])
    if len(V)==0: continue
    if V[:,2].max() > 1.60 and not o.hide_render:
        print(o.name, 'hide', o.hide_render, 'zmax', V[:,2].max().round(3), 'mats', [m.name if m else None for m in me.materials], 'orig', [m.name if m else None for m in o.data.materials])
        # material index usage
        mi = np.array([p.material_index for p in me.polygons])
        print('   mat idx counts', np.bincount(mi))
        if me.color_attributes:
            print('   colors', [(c.name, c.domain) for c in me.color_attributes])
# which object is at top center
print('hair modifiers', [m.type for m in bpy.data.objects['Mara_Hair'].modifiers])
