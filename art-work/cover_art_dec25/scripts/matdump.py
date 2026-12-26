import bpy, sys
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
print('obj mats', [m.name if m else None for m in ob.data.materials], 'slots', [(s.link, s.material.name if s.material else None) for s in ob.material_slots])
print('mods', [m.type for m in ob.modifiers])
for m in ob.data.materials:
    for n in m.node_tree.nodes:
        print(n.type, n.name)
        for i in n.inputs:
            if not i.is_linked:
                try: print('   ', i.name, i.default_value)
                except: pass
    for l in m.node_tree.links:
        print('link', l.from_node.name, l.from_socket.name, '->', l.to_node.name, l.to_socket.name)
sc=bpy.context.scene
print('curve shape', sc.cycles_curves.shape if hasattr(sc,'cycles_curves') else None)
print('transparent', sc.cycles.film_transparent)
