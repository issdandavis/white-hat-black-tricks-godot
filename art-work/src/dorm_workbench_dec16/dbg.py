
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    mw=o.matrix_world
    hits=0
    for v in o.data.vertices:
        w=mw@v.co   # blender coords: godot (x, z_b, -y_b)
        gx,gy,gz=w.x,w.z,-w.y
        if abs(gx)<0.03 and 0.89+0.40<gy<0.89+0.52 and abs(gz)<0.08: hits+=1; print(round(gx,3),round(gy-0.89,3),round(gz,3))
    if hits: print('HIT',o.name,hits)
