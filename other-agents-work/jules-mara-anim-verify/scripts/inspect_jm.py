import bpy, mathutils, math, sys

out = []
for path, label in [
    ('/workspace/college-hacker-game/godot_slice/assets/characters/jules/jules.glb', 'JULES'),
    ('/workspace/college-hacker-game/godot_slice/assets/characters/mara/mara.glb', 'MARA'),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    out.append(f"=== {label}: {arm.name} scale={tuple(round(x,3) for x in arm.scale)} rot={tuple(round(math.degrees(x),1) for x in arm.rotation_euler)} ===")
    mw = arm.matrix_world
    for bn in ['Root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head',
               'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l',
               'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r',
               'thigh_l', 'calf_l', 'foot_l', 'ball_l']:
        b = arm.data.bones.get(bn)
        if not b: continue
        h = mw @ b.head_local
        t = mw @ b.tail_local
        vec = (t - h).normalized()
        rm = (mw.to_3x3() @ b.matrix_local.to_3x3()).normalized()
        z_ax = rm @ mathutils.Vector((0,0,1))
        out.append(f"  {bn:12s} head=({h.x:+.3f},{h.y:+.3f},{h.z:+.3f}) dir=({vec.x:+.2f},{vec.y:+.2f},{vec.z:+.2f}) z=({z_ax.x:+.2f},{z_ax.y:+.2f},{z_ax.z:+.2f})")

print("\n".join(out), flush=True)
