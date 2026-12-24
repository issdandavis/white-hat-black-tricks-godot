import bpy, numpy as np
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks
B=np.array([tuple(k.co) for k in kb[0].data]); M=np.array([tuple(v.co) for v in me.vertices])
d=np.linalg.norm(B-M,axis=1)
print('BSC', body.name, 'maxdiff mm', round(d.max()*1000,2), 'n>0.5mm', int((d>0.0005).sum()), 'rel', [(k.name, round(k.value,3)) for k in kb[1:] if abs(k.value)>1e-4], 'use_relative', me.shape_keys.use_relative)
print('BSC mods', [(m.name,m.type) for m in body.modifiers])
