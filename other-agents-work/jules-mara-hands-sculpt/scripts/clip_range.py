import bpy, sys
import numpy as np
char, anim, clip = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=char)
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
bpy.ops.import_scene.gltf(filepath=anim)
act = bpy.data.actions[clip]
arm.animation_data.action = act
if hasattr(arm.animation_data, 'action_slot') and len(act.slots):
    arm.animation_data.action_slot = act.slots[0]
f0, f1 = act.frame_range
print("RANGE", clip, f0, f1)
for fr in np.linspace(f0, f1, 6):
    bpy.context.scene.frame_set(int(fr), subframe=fr - int(fr))
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    def bp(n): return np.round(np.array(ae.matrix_world @ ae.pose.bones[n].head), 3)
    print("F", round(fr,1), "hand_l", bp('hand_l'), "hand_r", bp('hand_r'), "spine3", bp('spine_03'))
# finger rotations at mid
fr=(f0+f1)/2
bpy.context.scene.frame_set(int(fr), subframe=fr-int(fr))
for side in 'lr':
    for f in ['index','middle','ring','pinky','thumb']:
        qs=[]
        for j in (1,2,3):
            pb=arm.pose.bones[f"{f}_0{j}_{side}"]
            q=pb.rotation_quaternion
            qs.append(tuple(round(x,3) for x in q))
        print("FING", side, f, qs)
# keyed bones
bones=set()
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                if fc.data_path.startswith('pose.bones'):
                    bones.add(fc.data_path.split('"')[1])
print("KEYED", len(bones), sorted(bones))
