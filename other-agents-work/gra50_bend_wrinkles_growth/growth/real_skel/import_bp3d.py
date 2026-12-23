# blender -b --factory-startup -P import_bp3d.py -- bones_dir out.blend
import bpy, sys, glob, os, json
a = sys.argv[sys.argv.index('--')+1:]
src, out = a[:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
names = {}
for f in sorted(glob.glob(os.path.join(src, '*.obj'))):
    nm = ''
    for l in open(f):
        if l.startswith('# English name'): nm = l.split(':', 1)[1].strip(); break
    before = set(bpy.data.objects)
    try:
        bpy.ops.wm.obj_import(filepath=f)
    except Exception:
        bpy.ops.import_scene.obj(filepath=f)
    for o in set(bpy.data.objects) - before:
        base = os.path.basename(f)[:-4]
        o.name = base + '|' + nm
        names[o.name] = nm
# mm -> m; BP3D axes: x left-right, y front-back, z up
for o in bpy.data.objects:
    o.scale = (0.001, 0.001, 0.001)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(scale=True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print('IMPORTED', len(names))
