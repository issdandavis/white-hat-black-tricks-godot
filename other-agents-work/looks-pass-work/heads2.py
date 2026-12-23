import bpy
for who in ["jules","mara","theo"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"/workspace/college-hacker-game/art-work/characters/3d/{who}.glb")
    dg=bpy.context.evaluated_depsgraph_get()
    allmin=9;allmax=-9;out=[]
    for o in bpy.data.objects:
        if o.type=="MESH":
            e=o.evaluated_get(dg); me=e.to_mesh()
            vs=[e.matrix_world@v.co for v in me.vertices]
            a,b=min(v.z for v in vs),max(v.z for v in vs); out.append((o.name,round(a,3),round(b,3)))
            if "hair_cards" not in o.name.lower() and "brow" not in o.name.lower(): allmin=min(allmin,a);allmax=max(allmax,b)
    print("H2",who,"skin+clothes min/max",round(allmin,3),round(allmax,3)); 
    print("H2",who,[x for x in out if x[0].lower().find('hair')>=0 or 'body' in x[0].lower() or 'cap' in x[0].lower()])
    for o in bpy.data.objects:
        if o.type=="ARMATURE": print("H2 arm scale",tuple(o.scale), tuple(o.location))
