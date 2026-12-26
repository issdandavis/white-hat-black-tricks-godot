import bpy, sys, math
import numpy as np
from mathutils import Vector
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
build_mara_hair()
F_c = (np.array(eye_centers('Mara')[0]) + np.array(eye_centers('Mara')[1])) / 2
c = Vector(F_c)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x = 700; sc.render.resolution_y = 800
sc.view_settings.view_transform = 'AgX'
view = sys.argv[sys.argv.index('--')+1]
vdir = {'front': Vector((0, -1, 0)), 'tq': Vector((0.6, -0.8, 0)).normalized(), 'side': Vector((1, -0.1, 0)).normalized(), 'back': Vector((0.5, 0.86, 0.1)).normalized()}[view]
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam)
cam_d.lens = 85
c2 = c + Vector((0, 0, 0.03))
cam.location = c2 + vdir * 0.85
cam.rotation_euler = (c2 - cam.location).normalized().to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam
def area(name, loc, energy, size, color):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (c - lo.location).normalized().to_track_quat('-Z', 'Y').to_euler()
area('key', c + Vector((0.9, -1.1, 0.7)), 90, 1.0, (1, 0.86, 0.72))
area('fill', c + Vector((-1.0, -1.0, 0.1)), 18, 1.6, (0.68, 0.8, 1))
area('rim', c + Vector((-0.3, 1.0, 0.8)), 160, 0.7, (0.8, 0.88, 1))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.04, 0.06, 0.10, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
sc.render.filepath = sys.argv[sys.argv.index('--')+2]
bpy.ops.render.render(write_still=True)
