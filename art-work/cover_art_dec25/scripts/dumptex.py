import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.import_scene.gltf(filepath=a[0])
for im in bpy.data.images:
    if im.size[0]>0:
        p=a[1]+'/'+im.name.replace('/','_')+'.png'
        im.filepath_raw=p; im.file_format='PNG'
        try: im.save(); print('saved', im.name, tuple(im.size), im.colorspace_settings.name)
        except Exception as e: print('fail', im.name, e)
