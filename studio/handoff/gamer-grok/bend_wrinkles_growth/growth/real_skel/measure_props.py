import bpy, sys
sys.argv += ['--', 'none']
src = open('grow_real_skeleton.py').read().split("if MODE in ('stages', 'all'):")[0]
exec(src)
sc, base = setup()
def zb(pred):
    zs = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and pred(o.name.lower()):
            zs += [ (o.matrix_world @ v.co).z for v in o.data.vertices ]
    return min(zs), max(zs)
print('age stature head/height leg(hip->sole)/height shoulder_width/height')
for age in (-0.5, 0.0, 0.75, 1.5, 4.0, 8.0, 13.0, 18.0):
    apply_stage(base, N, age)
    sole = zb(lambda n: True)[0]; top = zb(lambda n: True)[1]
    head_lo = zb(lambda n: 'mandible' in n)[0]
    hip = zb(lambda n: 'femur' in n)[1]
    H = top - sole
    sh = zb(lambda n: 'humerus' in n)
    xs = []
    for o in bpy.data.objects:
        if 'humerus' in o.name.lower():
            xs += [(o.matrix_world @ v.co).x for v in o.data.vertices]
    print(age, round(float(N['stature_frac'][sim_at(N, age)]), 3), round((top - head_lo) / H, 3), round((hip - sole) / H, 3), round((max(xs) - min(xs)) / H, 3), 'height_m', round(H, 3))
