import bpy, sys
for p in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=p)
    print('=== ',p)
    for o in bpy.data.objects:
        if o.type=='MESH':
            sk=[m.object.name for m in o.modifiers if m.type=='ARMATURE' and m.object]
            print(f'MESH {o.name} verts={len(o.data.vertices)} parent={o.parent.name if o.parent else None} arm={sk} mats={[m.name for m in o.data.materials]} dims={tuple(round(d,3) for d in o.dimensions)} vg={len(o.vertex_groups)} shape_keys={bool(o.data.shape_keys)}')
        elif o.type=='ARMATURE':
            print('ARM', o.name, len(o.data.bones), [b.name for b in o.data.bones][:60])
    for a in bpy.data.actions: print('ACT', a.name, tuple(round(x,1) for x in a.frame_range))
