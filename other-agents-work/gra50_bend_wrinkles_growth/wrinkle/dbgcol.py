import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
o=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
for c in o.data.color_attributes:
    n=len(c.data); arr=np.empty(n*4); c.data.foreach_get('color', arr); arr=arr.reshape(n,4)
    print('COL', c.name, c.domain, n, np.round(arr.min(0),3), np.round(arr.max(0),3))
    alpha=arr[:,3]; slots=np.floor(alpha*32); u,cnt=np.unique(slots, return_counts=True); print('  slots', dict(zip(u.astype(int).tolist(), cnt.tolist())))
    print('  sample', np.round(arr[arr[:,3]>0][:5],3))
