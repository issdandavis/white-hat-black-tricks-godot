import bpy, sys
from mathutils import Vector
for name in ["jules","mara","theo"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"/workspace/college-hacker-game/godot_slice/assets/characters/{name}/{name}.glb")
    lo=Vector((1e9,)*3); hi=Vector((-1e9,)*3)
    parts={}
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        # evaluated rest pose
        dg=bpy.context.evaluated_depsgraph_get()
        e=o.evaluated_get(dg)
        zs=[(o.matrix_world@Vector(c)).z for c in e.bound_box]
        parts[o.name]=(round(min(zs),3),round(max(zs),3))
        for c in e.bound_box:
            w=o.matrix_world@Vector(c)
            lo=Vector(map(min,lo,w)); hi=Vector(map(max,hi,w))
    print("RESULT",name,"zmin",round(lo.z,3),"zmax",round(hi.z,3),"x",round(lo.x,2),round(hi.x,2),"y",round(lo.y,2),round(hi.y,2))
    for k,v in parts.items():
        if 'Body' in k or 'Hair' in k or 'Cap' in k or 'Shoe' in k: print("  PART",name,k,v)
