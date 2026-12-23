import bpy, mathutils, math

def inspect_armature(glb_path, label):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if not arm:
        print(f"=== {label}: NO ARMATURE ===")
        return
    print(f"=== {label}: {arm.name} scale={tuple(round(x,3) for x in arm.scale)} rot={tuple(round(math.degrees(x),1) for x in arm.rotation_euler)} ===")
    mw = arm.matrix_world
    key_bones = ['root', 'Root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'Head',
                 'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l',
                 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r',
                 'thigh_l', 'calf_l', 'foot_l', 'ball_l']
    for bn in key_bones:
        b = arm.data.bones.get(bn)
        if not b:
            continue
        h = mw @ b.head_local
        t = mw @ b.tail_local
        vec = (t - h).normalized()
        rm = (mw.to_3x3() @ b.matrix_local.to_3x3()).normalized()
        z_ax = rm @ mathutils.Vector((0,0,1))
        print(f"  {bn:12s} head=({h.x:+.3f},{h.y:+.3f},{h.z:+.3f}) dir=({vec.x:+.2f},{vec.y:+.2f},{vec.z:+.2f}) z=({z_ax.x:+.2f},{z_ax.y:+.2f},{z_ax.z:+.2f})")
    print(f"  Actions ({len(bpy.data.actions)}): {[a.name for a in bpy.data.actions[:12]]}")

inspect_armature('/workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL1_Standard.glb', 'UAL1')
inspect_armature('/workspace/college-hacker-game/godot_slice/assets/characters/jules/jules.glb', 'JULES')
inspect_armature('/workspace/college-hacker-game/godot_slice/assets/characters/mara/mara.glb', 'MARA')
