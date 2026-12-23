import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='bp3d_skeleton.blend')
for o in sorted(bpy.data.objects, key=lambda o: o.name.split('|')[1]):
    pts=[o.matrix_world @ Vector(c) for c in o.bound_box]
    zs=[p.z for p in pts]; xs=[p.x for p in pts]
    print(f"{o.name} | z {min(zs):.3f}..{max(zs):.3f} | x {min(xs):.3f}..{max(xs):.3f}")
