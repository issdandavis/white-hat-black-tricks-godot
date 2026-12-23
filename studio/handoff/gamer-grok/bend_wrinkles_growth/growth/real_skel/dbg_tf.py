import bpy, sys
sys.argv += ['--', 'none']
src = open('grow_real_skeleton.py').read().split("if MODE in ('stages', 'all'):")[0]
exec(src)
for age in (0.0, 4.0, 18.0):
    for nm, data in (('N', N), ('D', D)):
        k = sim_at(data, age); st = float(data['stature_frac'][k])
        print(age, nm, 'stature', round(st,3), {r: round(thickness_factor(data, age, r, st), 2) for r in ['thigh_L','upperarm_L','spine_mid','head','pelvis','hand_L']})
