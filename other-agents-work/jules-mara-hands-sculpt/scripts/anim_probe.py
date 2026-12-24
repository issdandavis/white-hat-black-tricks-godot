import bpy, sys
from mathutils import Vector
char, anim = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=char)
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
before = set(bpy.data.objects)
acts_before = set(bpy.data.actions)
bpy.ops.import_scene.gltf(filepath=anim)
new_objs = [o for o in bpy.data.objects if o not in before]
new_arms = [o for o in new_objs if o.type=='ARMATURE']
print("NEW OBJS", [(o.name, o.type) for o in new_objs])
print("ARM anim", arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None)
for a in new_arms:
    print("NEWARM", a.name, a.animation_data.action.name if a.animation_data and a.animation_data.action else None, "nla", [ (t.name, [s.name for s in t.strips]) for t in a.animation_data.nla_tracks] if a.animation_data else None)
print("ACTIONS", sorted(a.name for a in bpy.data.actions if a not in acts_before))
print("bones equal", [b.name for b in arm.data.bones] == [b.name for b in new_arms[0].data.bones] if new_arms else None)
