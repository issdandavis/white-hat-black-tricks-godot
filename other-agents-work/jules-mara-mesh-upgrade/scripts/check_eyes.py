
import bpy
from mathutils import Vector

# Check eye bones in jules.glb AND in jules_tasks_cutscenes.glb
for path, label in [
    ("/workspace/college-hacker-game/art-work/characters/3d/jules.glb", "jules.glb"),
    ("/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_animations/jules_tasks_cutscenes.glb", "jules_anims"),
]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    print(f"\n=== {label} ===")
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if arm:
        for bname in ['head', 'eye.L', 'eye.R']:
            b = arm.data.bones.get(bname)
            if b:
                print(f"  bone {bname}: head={tuple(round(x,4) for x in b.head_local)}, tail={tuple(round(x,4) for x in b.tail_local)}")
    print("  actions:", [a.name for a in bpy.data.actions][:5])
    # Check if any action has fcurves for eye.L or eye.R
    eye_fc = []
    for act in bpy.data.actions:
        for layer in getattr(act, "layers", []):
            for strip in getattr(layer, "strips", []):
                for bag in getattr(strip, "channelbags", []):
                    for fc in bag.fcurves:
                        if "eye." in fc.data_path:
                            eye_fc.append((act.name, fc.data_path, fc.array_index, round(fc.evaluate(0), 4)))
    print("  eye fcurves sample:", eye_fc[:12])
    # Check Eye mesh face normals (outward or inward?)
    for en in ['Jules_Eye_L', 'Jules_Eye_R']:
        o = bpy.data.objects.get(en)
        if o:
            me = o.data
            c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
            dots = [(v.co - c).normalized().dot(v.normal) for v in me.vertices if (v.co - c).length > 1e-6]
            print(f"  {en}: outward_dot avg={sum(dots)/len(dots):.3f}, min={min(dots):.3f}, mats={[m.name for m in me.materials]}")
