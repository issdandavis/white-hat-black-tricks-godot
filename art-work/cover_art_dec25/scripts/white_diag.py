import bpy, sys
from mathutils import Vector
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
mode = sys.argv[sys.argv.index('--')+1]
if mode == 'nostrands': ob.hide_render = True
if mode == 'noshell':
    bpy.data.objects['Mara_Hair'].hide_render = True
if mode == 'nobun':
    bpy.data.objects['Mara_HairBun'].hide_render = True
sc = bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=24
sc.render.resolution_x=350; sc.render.resolution_y=400
c = Vector((0,-0.116,1.55))
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam); cam_d.lens=85
c2=c+Vector((0,0,0.03))
cam.location=c2+Vector((0,-0.85,0)); cam.rotation_euler=(c2-cam.location).normalized().to_track_quat('-Z','Y').to_euler(); sc.camera=cam
def area(name, loc, energy, size, color):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (c - lo.location).normalized().to_track_quat('-Z', 'Y').to_euler()
area('key', c + Vector((0.9, -1.1, 0.7)), 90, 1.0, (1, 0.86, 0.72))
area('rim', c + Vector((-0.3, 1.0, 0.8)), 160, 0.7, (0.8, 0.88, 1))
w=bpy.data.worlds.new('w'); sc.world=w
sc.render.filepath=f'work/wd_{mode}.png'
bpy.ops.render.render(write_still=True)
for nm in ('Mara_Hair','Mara_HairBun'):
    o=bpy.data.objects[nm]
    for m in o.data.materials:
        b=m.node_tree.nodes.get('Principled BSDF')
        print(nm, m.name, tuple(round(x,3) for x in b.inputs['Base Color'].default_value), 'linked', b.inputs['Base Color'].is_linked)
