import bpy, sys
sys.argv = [a for a in sys.argv]
sys.path.append('/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25/scripts')
import hand_hair as H
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = H.import_char(H.HERE + '/models/mara_src_v11fix.glb', 'Mara')
F = H.build()
for o in bpy.data.objects:
    if o.type in ('MESH','CURVES'):
        print('OBJ', o.name, 'hide_render', o.hide_render, [m.name for m in o.data.materials])
cp = bpy.data.objects['Mara_HandCap']
for m in cp.data.materials:
    print('capmat', m.name, tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value))
import numpy as np
V = np.array([tuple(v.co) for v in cp.data.vertices])
print('cap world bounds', V.min(0), V.max(0), 'n', len(V))
bpy.ops.wm.save_as_mainfile(filepath=H.HERE + '/work/dbg.blend')
