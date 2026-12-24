import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
before=set(bpy.data.actions)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for a in bpy.data.objects:
    if a.type=='ARMATURE' and a!=arm and a.animation_data:
        for t in a.animation_data.nla_tracks:
            for s in t.strips:
                if s.action: print("CLIP", t.name, tuple(s.action.frame_range))
