import bpy, math
from mathutils import Vector, Matrix, Quaternion

FINGERS = ["index", "middle", "ring", "pinky", "thumb"]

def world_rot(arm, pb):
    return (arm.matrix_world @ pb.matrix).to_3x3().normalized()

for path, label in [
    ('/workspace/college-hacker-game/godot_slice/assets/characters/jules/jules.glb', 'JULES'),
    ('/workspace/college-hacker-game/godot_slice/assets/characters/mara/mara.glb', 'MARA'),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    # reset pose
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (1,0,0,0)
        pb.location = (0,0,0)
    bpy.context.view_layer.update()
    print(f"########## {label} ##########", flush=True)
    for side in ("l", "r"):
        hand = arm.pose.bones[f"hand_{side}"]
        hw = arm.matrix_world @ hand.matrix
        R = hw.to_3x3().normalized()
        axes = {"X": R @ Vector((1,0,0)), "Y": R @ Vector((0,1,0)), "Z": R @ Vector((0,0,1))}
        print(f"--- hand_{side} world axes: " + " ".join(f"{k}=({v.x:+.2f},{v.y:+.2f},{v.z:+.2f})" for k, v in axes.items()), flush=True)
        # positions of knuckles
        for f in FINGERS:
            pts = []
            for j in (1,2,3):
                bn = f"{f}_0{j}_{side}"
                b = arm.data.bones[bn]
                h = arm.matrix_world @ b.head_local
                t = arm.matrix_world @ b.tail_local
                pts.append((h, t))
            tip = pts[-1][1]
            base = pts[0][0]
            # local axes of each phalanx
            info = []
            for j in (1,2,3):
                bn = f"{f}_0{j}_{side}"
                pb = arm.pose.bones[bn]
                Rb = world_rot(arm, pb)
                lx = Rb @ Vector((1,0,0)); ly = Rb @ Vector((0,1,0)); lz = Rb @ Vector((0,0,1))
                info.append(f"{bn}: X=({lx.x:+.2f},{lx.y:+.2f},{lx.z:+.2f}) Y=({ly.x:+.2f},{ly.y:+.2f},{ly.z:+.2f}) Z=({lz.x:+.2f},{lz.y:+.2f},{lz.z:+.2f})")
            print(f"  {f}_{side} base=({base.x:+.3f},{base.y:+.3f},{base.z:+.3f}) tip=({tip.x:+.3f},{tip.y:+.3f},{tip.z:+.3f})", flush=True)
            for s in info:
                print("     " + s, flush=True)

        # Test each axis/sign: rotate finger _01 by +35 and -35 about local X, Y, Z and measure tip displacement
        # relative to palm normal. Determine palm normal: cross of (middle base - wrist? ) ... use hand local axes printed above.
        for f in FINGERS:
            bn1 = f"{f}_01_{side}"
            res = []
            for ax_i, ax in enumerate("XYZ"):
                for sgn in (1, -1):
                    for pb in arm.pose.bones:
                        pb.rotation_quaternion = (1,0,0,0)
                    bpy.context.view_layer.update()
                    tip_bn = f"{f}_03_{side}"
                    t0 = (arm.matrix_world @ arm.pose.bones[tip_bn].tail).copy()
                    pb = arm.pose.bones[bn1]
                    e = [0,0,0]; e[ax_i] = math.radians(35*sgn)
                    pb.rotation_quaternion = Quaternion(Vector([1 if k==ax_i else 0 for k in range(3)]), math.radians(35*sgn))
                    bpy.context.view_layer.update()
                    t1 = (arm.matrix_world @ arm.pose.bones[tip_bn].tail).copy()
                    d = t1 - t0
                    res.append(f"{'+' if sgn>0 else '-'}{ax}: d=({d.x:+.3f},{d.y:+.3f},{d.z:+.3f})")
            print(f"  TEST {bn1} 35deg -> " + " | ".join(res), flush=True)
        for pb in arm.pose.bones:
            pb.rotation_quaternion = (1,0,0,0)
print("DONE", flush=True)
