import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='mara_p2c.blend')
b=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
A=[v.co.copy() for v in b.data.shape_keys.key_blocks[0].data]
bpy.ops.wm.open_mainfile(filepath='mara_p2d.blend')
b=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
B=[v.co.copy() for v in b.data.shape_keys.key_blocks[0].data]
d=[(A[i]-B[i]).length for i in range(len(A))]
print('CMP max mm', max(d)*1000, 'moved', sum(1 for x in d if x>1e-5))
print('mods', [m.type for m in b.modifiers])
