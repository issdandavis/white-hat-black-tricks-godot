import bpy, sys
out=sys.argv[sys.argv.index('--')+1]
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.has_custom_normals:
        bpy.context.view_layer.objects.active=o
        o.select_set(True)
        try:
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
            print('cleared', o.name)
        except Exception as e: print('fail', o.name, e)
        o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=out)
