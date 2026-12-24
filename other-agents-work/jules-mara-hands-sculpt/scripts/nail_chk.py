import bpy, numpy as np
for o in bpy.data.objects:
    if '_Nail_' in o.name:
        V=np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        print('NC', o.name, len(V), (V.max(0)-V.min(0)).round(4), 'mods', [m.type for m in o.modifiers], 'parent', o.parent.name if o.parent else None)
