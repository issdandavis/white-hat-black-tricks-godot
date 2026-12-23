"""Render an OBJ hand from dorsal / palm / side using PCA axes. Clay material, EEVEE.
Run: blender -b -P scripts/render_obj_views.py -- <in.obj> <out_prefix> [dorsal_sign]
Writes <out_prefix>_dorsal.png, _palm.png, _side.png
"""
import bpy, sys, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
src, prefix = a[0], a[1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.obj_import(filepath=src)
ob = max([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: len(o.data.vertices))  # skip the startup Cube
me = ob.data
V = np.array([tuple(ob.matrix_world @ v.co) for v in me.vertices])
C = V.mean(0); X = V - C
ev, evec = np.linalg.eigh(np.cov(X.T))
order = np.argsort(ev)[::-1]
length_ax = evec[:, order[0]]; width_ax = evec[:, order[1]]; thick_ax = evec[:, order[2]]
# orient length axis so the wrist (wider end) is negative: compare spread at both ends
t = X @ length_ax
w = X @ width_ax
lo = np.ptp(w[t < np.percentile(t, 15)]); hi = np.ptp(w[t > np.percentile(t, 85)])
if lo < hi:  # wrist end should be the wider one incl. thumb base; fingertips narrower
    length_ax = -length_ax
ext = np.ptp(X @ length_ax)
center = Vector(C + length_ax * ext * 0.05)
size = ext
mat = bpy.data.materials.new('clay'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.8, 0.55, 0.42, 1)
bsdf.inputs['Roughness'].default_value = 0.55
for _o in [o for o in bpy.data.objects if o.type=='MESH']:
    _o.data.materials.clear(); _o.data.materials.append(mat)
for p in me.polygons: p.use_smooth = True

def render(view, camdir, up):
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = size * 1.15
    co = bpy.data.objects.new('cam', cam); bpy.context.scene.collection.objects.link(co)
    cd = Vector(camdir).normalized()
    co.location = center + cd * size * 2
    rot = (center - co.location).to_track_quat('-Z', 'Y')
    co.rotation_euler = rot.to_euler()
    bpy.context.scene.camera = co
    ld = bpy.data.lights.new('key', 'AREA'); ld.energy = float(__import__('os').environ.get('KEY', '40')); ld.size = size
    lo = bpy.data.objects.new('key', ld); bpy.context.scene.collection.objects.link(lo)
    lo.location = center + cd * size + Vector(length_ax) * size * 0.6 + Vector(width_ax) * size * 0.5
    lo.rotation_euler = (center - lo.location).to_track_quat('-Z', 'Y').to_euler()
    ld2 = bpy.data.lights.new('fill', 'AREA'); ld2.energy = float(__import__('os').environ.get('FILL', '12')); ld2.size = size
    lo2 = bpy.data.objects.new('fill', ld2); bpy.context.scene.collection.objects.link(lo2)
    lo2.location = center + cd * size - Vector(width_ax) * size * 0.8
    lo2.rotation_euler = (center - lo2.location).to_track_quat('-Z', 'Y').to_euler()
    wld = bpy.data.worlds.new('w'); wld.use_nodes = True
    wld.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
    wld.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    bpy.context.scene.world = wld
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 900; sc.render.resolution_y = 700
    sc.render.filepath = f'{prefix}_{view}.png'
    bpy.ops.render.render(write_still=True)
    for o in [co, lo, lo2]: bpy.data.objects.remove(o, do_unlink=True)
    print('RENDERED', sc.render.filepath)

render('A', thick_ax, length_ax)
render('B', -thick_ax, length_ax)
render('side', width_ax, length_ax)
