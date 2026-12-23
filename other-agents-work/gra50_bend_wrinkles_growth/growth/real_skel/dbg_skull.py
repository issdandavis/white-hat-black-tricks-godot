import bpy, numpy as np
src = open('grow_real_skeleton.py').read().split("if MODE in ('stages', 'all'):")[0]
exec(src)
sc, base = setup()
for cond, data in (('normal', N), ('disuse', D)):
    for age in (8.0, 18.0):
        apply_stage(base, data, age)
        for o in bpy.data.objects:
            if o.type == 'MESH' and any(k in o.name.lower() for k in ['frontal', 'parietal', 'hip bone', 'sacrum', 'rib']):
                V = np.array([v.co[:] for v in o.data.vertices])
                print(cond, age, o.name[:40], np.round(V.min(0), 3), np.round(V.max(0), 3), 'tf', round(thickness_factor(data, age, region_of(o.name), float(data['stature_frac'][sim_at(data, age)])), 3), 'hide', o.hide_render)
