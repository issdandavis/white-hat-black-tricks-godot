import bpy, sys
from mathutils import Vector
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
ob.hide_render = True
mode = sys.argv[sys.argv.index('--')+1]
def emis(o, col):
    m = bpy.data.materials.new('emis_'+o.name); m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1)
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    o.data.materials.clear(); o.data.materials.append(m)
if mode=='emit':
    emis(bpy.data.objects['Mara_Hair'], (1,0,0))
    emis(bpy.data.objects['Mara_HairBun'], (0,1,0))
    emis(bpy.data.objects['Mara_Body'], (0,0,1))
sc = bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16
sc.render.resolution_x=350; sc.render.resolution_y=400
c = Vector((0,-0.116,1.55))
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam); cam_d.lens=85
c2=c+Vector((0,0,0.03))
cam.location=c2+Vector((0,-0.85,0)); cam.rotation_euler=(c2-cam.location).normalized().to_track_quat('-Z','Y').to_euler(); sc.camera=cam
ld = bpy.data.lights.new('rim', 'AREA'); ld.energy = 160; ld.size = 0.7
lo = bpy.data.objects.new('rim', ld); sc.collection.objects.link(lo); lo.location = c + Vector((-0.3, 1.0, 0.8))
lo.rotation_euler = (c - lo.location).normalized().to_track_quat('-Z', 'Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w
sc.render.filepath=f'work/wd4_{mode}.png'
bpy.ops.render.render(write_still=True)
