import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index('--')+1])
for o in bpy.data.objects: print('OBJ', o.name, o.type, len(o.data.vertices) if o.type=='MESH' else '')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('ARM', arm.name, 'ad', arm.animation_data)
if arm.animation_data:
  for t in arm.animation_data.nla_tracks:
    for s in t.strips: print('TRACK', t.name, s.action.name, s.action_slot.identifier if s.action_slot else None, tuple(s.action.frame_range))
print('ACTIONS', len(bpy.data.actions))
