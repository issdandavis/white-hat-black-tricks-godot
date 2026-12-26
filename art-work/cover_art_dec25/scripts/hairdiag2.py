import bpy, sys
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
import mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = mara_hair.build_mara_hair(prm={'color': (0.8, 0.02, 0.02)})
for o in bpy.data.objects:
    if o.name in ('Mara_Hair','Mara_HairBun'):
        print(o.name, [m.name for m in o.data.materials], [m.name for m in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.materials])
        print('  slots', [(s.link, s.material.name if s.material else None) for s in o.material_slots])
