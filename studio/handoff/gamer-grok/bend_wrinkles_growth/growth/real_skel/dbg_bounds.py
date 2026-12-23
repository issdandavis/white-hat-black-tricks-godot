import bpy, sys
sys.argv += ['--', 'none']
src = open('grow_real_skeleton.py').read().split("if MODE in ('stages', 'all'):")[0]
exec(src)
sc, base = setup()
print('base', len(base), 'objs', len(bpy.data.objects), [o.type for o in bpy.data.objects][:5])
apply_stage(base, N, 0.0)
o = [o for o in bpy.data.objects if o.type=='MESH'][0]
print(o.name, o.name in base, len(o.data.vertices), base[o.name][:2] if o.name in base else None, [tuple(v.co) for v in o.data.vertices[:2]])
