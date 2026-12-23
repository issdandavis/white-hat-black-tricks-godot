import bpy, sys, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='bp3d_skeleton.blend')
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
sc.display.shading.single_color = (0.86, 0.80, 0.66); sc.display.shading.show_shadows = True
sc.display.shading.show_cavity = True
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.12, 0.13, 0.15)
sc.render.resolution_x = 600; sc.render.resolution_y = 1000
pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
print('BOUNDS', tuple(mn), tuple(mx))
ctr = (mn + mx) / 2
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(mx.z - mn.z, (mx.x - mn.x) * 1000 / 600) * 1.08
co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co)
for nm, d in (('front', Vector((0, -1, 0))), ('side', Vector((-1, 0, 0)))):
    co.location = ctr + d * 5
    co.rotation_euler = (ctr - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.filepath = f'renders_adult_{nm}.png'
    bpy.ops.render.render(write_still=True)
