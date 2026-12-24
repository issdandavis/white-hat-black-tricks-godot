import bpy, sys, bmesh
from mathutils import Vector
path = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
for o in bpy.data.objects:
    if o.type=='MESH':
        sk = len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0
        print("MESH", o.name, len(o.data.vertices), len(o.data.polygons), "sk", sk, "parent", o.parent.name if o.parent else None, [m.name for m in o.data.materials if m])
    elif o.type=='ARMATURE':
        print("ARM", o.name, len(o.data.bones))
        for b in o.data.bones:
            if any(k in b.name for k in ['hand','thumb','index','middle','ring','pinky','lowerarm','upperarm']):
                print("   BONE", b.name, "head", tuple(round(c,4) for c in b.head_local), "tail", tuple(round(c,4) for c in b.tail_local), "parent", b.parent.name if b.parent else None)
for a in bpy.data.actions:
    print("ACTION", a.name)
