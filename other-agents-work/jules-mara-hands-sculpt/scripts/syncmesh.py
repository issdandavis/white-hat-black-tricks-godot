import bpy, sys
out=sys.argv[sys.argv.index('--')+1]
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        me=o.data; kb=me.shape_keys.key_blocks[0]
        for i,v in enumerate(me.vertices): v.co=kb.data[i].co
        if me.has_custom_normals:
            bpy.context.view_layer.objects.active=o; o.select_set(True)
            try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
            except Exception as e: print('fail',e)
            o.select_set(False)
        me.update()
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SYNCED',out)
