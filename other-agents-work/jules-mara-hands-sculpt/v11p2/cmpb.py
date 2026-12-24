import bpy, numpy as np, sys
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        kb=o.data.shape_keys.key_blocks
        b=np.array([tuple(k.co) for k in kb[0].data]); m=np.array([tuple(v.co) for v in o.data.vertices])
        print(o.name,'basis z range',b[:,2].min().round(3),b[:,2].max().round(3),'mesh-basis',np.abs(m-b).max(), 'sum basis', b.sum().round(4))
