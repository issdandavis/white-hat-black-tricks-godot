import bpy, numpy as np
for o in bpy.data.objects:
    if 'nail' in o.name.lower() and o.name.lower().endswith('index_l'):
        me=o.data
        info=[]
        for a in me.color_attributes:
            arr=np.array([tuple(d.color) for d in a.data])
            info.append((a.name, a.domain, a.data_type, np.round(arr.mean(0),3), np.round(arr.min(0),3)))
        co=np.array([tuple(v.co) for v in me.vertices])
        print('N5',o.name, info, 'local bbox', np.round(co.max(0)-co.min(0),4), 'nverts',len(co))
        # duplicate?
print('N5 all nail objs', [o.name for o in bpy.data.objects if 'nail' in o.name.lower()])
