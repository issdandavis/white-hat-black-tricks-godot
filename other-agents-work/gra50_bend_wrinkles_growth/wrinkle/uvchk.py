import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
o=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
for u in o.data.uv_layers:
    arr=np.empty(len(u.data)*2); u.data.foreach_get('uv', arr); arr=arr.reshape(-1,2)
    print('UV', u.name, np.round(arr.min(0),4), np.round(arr.max(0),4))
print('COLS', [(c.name) for c in o.data.color_attributes])
