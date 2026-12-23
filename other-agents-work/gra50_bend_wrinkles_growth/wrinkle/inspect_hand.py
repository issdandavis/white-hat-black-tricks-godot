import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
for o in bpy.data.objects:
    if o.type=='MESH': print('MESH', o.name, len(o.data.vertices), [m.name if m else None for m in o.data.materials], [u.name for u in o.data.uv_layers], [c.name for c in o.data.color_attributes])
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
print('mods', [m.type for m in body.modifiers])
print('groups', [g.name for g in body.vertex_groups if any(k in g.name for k in ('hand','index','thumb'))])
for s in 'r':
  for f in ['index','middle','ring','pinky','thumb']:
    for j in (1,2,3):
        b=arm.data.bones.get(f'{f}_0{j}_{s}')
        if b: print(b.name, 'len %.4f'%b.length, 'head', np.round(arm.matrix_world@b.head_local,4), 'tail', np.round(arm.matrix_world@b.tail_local,4))
  b=arm.data.bones['hand_'+s]; print('hand', np.round(arm.matrix_world@b.head_local,4), np.round(arm.matrix_world@b.tail_local,4))
# rest pose?
print('actions', [x.name for x in bpy.data.actions][:5])
