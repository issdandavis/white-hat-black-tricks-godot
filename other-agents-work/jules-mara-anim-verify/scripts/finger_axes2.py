import bpy, math
from mathutils import Vector, Quaternion, Euler

FINGERS = ["index", "middle", "ring", "pinky"]

def fmt(v):
    return f"({v.x:+.2f},{v.y:+.2f},{v.z:+.2f})"

for path, label in [
    ('/workspace/college-hacker-game/godot_slice/assets/characters/jules/jules.glb', 'JULES'),
    ('/workspace/college-hacker-game/godot_slice/assets/characters/mara/mara.glb', 'MARA'),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (1,0,0,0)
    bpy.context.view_layer.update()
    print(f"########## {label} ##########", flush=True)
    for side in ("l", "r"):
        P = lambda bn, tail=False: (arm.matrix_world @ (arm.pose.bones[bn].tail if tail else arm.pose.bones[bn].head)).copy()
        wrist = P(f"hand_{side}")
        idx = P(f"index_01_{side}")
        mid = P(f"middle_01_{side}")
        pky = P(f"pinky_01_{side}")
        thb = P(f"thumb_02_{side}")
        fwd = (mid - wrist).normalized()
        across = (idx - pky).normalized()  # pinky -> index (thumb side)
        n = fwd.cross(across).normalized()
        # thumb base lies on palm side
        if (thb - wrist).dot(n) < 0:
            n = -n
        print(f"--- {side}: palm normal (toward palm) = {fmt(n)}; thumb-side dir = {fmt(across)}", flush=True)

        def tip(f):
            return P(f"{f}_03_{side}", True)

        tests = []
        for f in FINGERS + ["thumb"]:
            for j in (1, 2, 3):
                bn = f"{f}_0{j}_{side}"
                row = []
                for ax_i, ax in enumerate("XZ"):
                    for sgn in (1, -1):
                        pb = arm.pose.bones[bn]
                        pb.rotation_quaternion = Quaternion(Vector([1 if k == ax_i else 0 for k in range(3)]), math.radians(30 * sgn))
                        bpy.context.view_layer.update()
                        t1 = tip(f)
                        pb.rotation_quaternion = (1,0,0,0)
                        bpy.context.view_layer.update()
                        t0 = tip(f)
                        d = t1 - t0
                        toward_palm = d.dot(n)
                        toward_thumb = d.dot(across)
                        row.append(f"{'+' if sgn>0 else '-'}{ax}: palm={toward_palm:+.3f} thumbdir={toward_thumb:+.3f}")
                print(f"   {bn}: " + " | ".join(row), flush=True)
print("DONE", flush=True)
