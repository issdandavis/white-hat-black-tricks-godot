import bpy, math
from mathutils import Vector, Quaternion
F = ["index", "middle", "ring", "pinky"]
def adduction_sign(finger, side):
    if finger == "middle": return 0.0
    if side == "l": return -1.0 if finger == "index" else 1.0
    return 1.0 if finger == "index" else -1.0
for path, label in [('/workspace/college-hacker-game/godot_slice/assets/characters/jules/jules.glb','JULES'),('/workspace/college-hacker-game/godot_slice/assets/characters/mara/mara.glb','MARA')]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for pb in arm.pose.bones:
        pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0)
    bpy.context.view_layer.update()
    print("####", label, flush=True)
    for side in "lr":
        tip = lambda f: (arm.matrix_world @ arm.pose.bones[f"{f}_03_{side}"].tail).copy()
        base = {f: (arm.matrix_world @ arm.pose.bones[f"{f}_01_{side}"].head).copy() for f in F}
        # rest spread: angle between adjacent fingers
        dirs = {f: (tip(f) - base[f]).normalized() for f in F}
        spread = [round(math.degrees(dirs[a].angle(dirs[b])),1) for a,b in zip(F, F[1:])]
        print(f"  {side} rest adjacent-finger angles deg: {spread}", flush=True)
        for f in ("index","ring","pinky"):
            sgn = adduction_sign(f, side)
            others = [g for g in F if g != f]
            d0 = sum((tip(f)-tip(g)).length for g in others)
            pb = arm.pose.bones[f"{f}_01_{side}"]
            pb.rotation_quaternion = Quaternion((0,0,1), math.radians(8*sgn))
            bpy.context.view_layer.update()
            d1 = sum((tip(f)-tip(g)).length for g in others)
            pb.rotation_quaternion = (1,0,0,0); bpy.context.view_layer.update()
            print(f"   {f}_{side} adduct {8*sgn:+.0f}deg Z: dist-to-others {d0:.4f} -> {d1:.4f} {'OK closer' if d1 < d0 else 'WRONG farther'}", flush=True)
print("DONE", flush=True)
