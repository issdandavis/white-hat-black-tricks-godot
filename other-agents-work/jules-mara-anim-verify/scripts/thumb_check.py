import bpy, math
from mathutils import Vector, Quaternion
for path, label in [('/workspace/college-hacker-game/godot_slice/assets/characters/jules/jules.glb','JULES'),('/workspace/college-hacker-game/godot_slice/assets/characters/mara/mara.glb','MARA')]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for pb in arm.pose.bones:
        pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0)
    bpy.context.view_layer.update()
    print("####", label, flush=True)
    for side in "lr":
        W = lambda bn, tail=False: (arm.matrix_world @ (arm.pose.bones[bn].tail if tail else arm.pose.bones[bn].head)).copy()
        idx_base = W(f"index_01_{side}"); idx_tip = W(f"index_03_{side}", True)
        idx_mid = (idx_base + idx_tip) * 0.5
        tt = lambda: W(f"thumb_03_{side}", True)
        d0 = (tt() - idx_mid).length
        for j in (1, 2):
            for ax, ai in (("X",0),("Y",1),("Z",2)):
                for sgn in (1,-1):
                    pb = arm.pose.bones[f"thumb_0{j}_{side}"]
                    pb.rotation_quaternion = Quaternion(Vector([1 if k==ai else 0 for k in range(3)]), math.radians(25*sgn))
                    bpy.context.view_layer.update()
                    d1 = (tt() - idx_mid).length
                    pb.rotation_quaternion=(1,0,0,0); bpy.context.view_layer.update()
                    print(f"  thumb_0{j}_{side} {'+' if sgn>0 else '-'}{ax} 25deg: thumbTip->indexMid {d0:.4f} -> {d1:.4f} ({d1-d0:+.4f})", flush=True)
print("DONE", flush=True)
