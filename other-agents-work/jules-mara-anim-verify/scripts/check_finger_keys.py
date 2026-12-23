import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/workspace/jules-mara-anim-verify/exports/jules_tasks_cutscenes.glb')
arm = next(o for o in bpy.data.objects if o.type=='ARMATURE')
print("actions", [a.name for a in bpy.data.actions], flush=True)
for act in bpy.data.actions:
    if act.name not in ("talk_excited_explain", "idle_casual"): continue
    arm.animation_data_create(); arm.animation_data.action = act
    if hasattr(arm.animation_data, "action_slot") and len(act.slots): arm.animation_data.action_slot = act.slots[0]
    f = int(act.frame_range[0] + 0.28*(act.frame_range[1]-act.frame_range[0]))
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    out=[]
    for bn in ["index_01_r","index_02_r","middle_01_r","pinky_01_r","thumb_01_r","index_01_l","middle_01_l","thumb_01_l"]:
        q = arm.pose.bones[bn].rotation_quaternion
        e = q.to_euler('XYZ')
        out.append(f"{bn}=({math.degrees(e.x):+.1f},{math.degrees(e.y):+.1f},{math.degrees(e.z):+.1f})")
    print(act.name, "frame", f, " | ".join(out), flush=True)
print("DONE", flush=True)
