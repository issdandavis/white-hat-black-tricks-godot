import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.endswith('_Body'):
        print('ATTRS', o.name, [(c.name, c.domain, c.data_type) for c in o.data.color_attributes], [u.name for u in o.data.uv_layers])
        for u in o.data.uv_layers:
            arr=np.empty(len(u.data)*2); u.data.foreach_get('uv', arr); arr=arr.reshape(-1,2)
            print('  UV', u.name, np.round(arr.min(0),4), np.round(arr.max(0),4), np.unique(np.round(arr[:,1],4)).size)
