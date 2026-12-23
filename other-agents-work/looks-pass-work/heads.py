import bpy, sys
from mathutils import Vector
for who in ["jules","mara","theo"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"/workspace/college-hacker-game/art-work/characters/3d/{who}.glb")
    zs={}
    for o in bpy.data.objects:
        if o.type=="MESH":
            vs=[o.matrix_world@v.co for v in o.data.vertices]
            zs[o.name]=(min(v.z for v in vs),max(v.z for v in vs))
    eyes=[n for n in zs if "eye" in n.lower() and "brow" not in n.lower() and "lash" not in n.lower()]
    bones={}
    for o in bpy.data.objects:
        if o.type=="ARMATURE":
            for b in o.pose.bones:
                if b.name.lower() in ("head","neck","neck_01","neck_02","spine_05","spine_04"): bones[b.name]=round((o.matrix_world@b.head).z,3)
    body=[n for n in zs if n.lower().endswith("_body")]
    print("HEAD", who, "body z", [tuple(round(x,3) for x in zs[n]) for n in body], "eyes", [(n,tuple(round(x,3) for x in zs[n])) for n in eyes][:3], "bones", bones)
