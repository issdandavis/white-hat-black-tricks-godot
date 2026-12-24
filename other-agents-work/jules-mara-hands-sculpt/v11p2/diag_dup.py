import bpy
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
print('FILE', bpy.data.filepath.split('/')[-1])
print('OBJS', [(o.name,o.type,o.hide_render) for o in bpy.data.objects])
print('MODS', [(m.name,m.type) for m in body.modifiers])
me=body.data
print('slots', [(s.material.name if s.material else None) for s in body.material_slots])
from collections import Counter
print('mat per poly', Counter(p.material_index for p in me.polygons))
print('smooth', Counter(p.use_smooth for p in me.polygons))
print('autosmooth', getattr(me,'use_auto_smooth',None), me.has_custom_normals)
