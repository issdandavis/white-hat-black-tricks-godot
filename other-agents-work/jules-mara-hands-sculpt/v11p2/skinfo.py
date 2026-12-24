import bpy, numpy as np
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        kb=o.data.shape_keys.key_blocks
        b=np.array([tuple(k.co) for k in kb[0].data]); m=np.array([tuple(v.co) for v in o.data.vertices])
        print(o.name, len(kb), 'rel', o.data.shape_keys.use_relative, 'mesh-basis max', np.abs(m-b).max())
        for k in kb[1:]:
            x=np.array([tuple(q.co) for q in k.data]); d=np.linalg.norm(x-b,axis=1)
            print('   ',k.name, 'max', round(d.max()*1000,2), 'n>0.1mm', int((d>1e-4).sum()), 'val', k.value)
