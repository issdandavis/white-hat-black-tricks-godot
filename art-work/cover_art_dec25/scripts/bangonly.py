import bpy, sys
from mathutils import Vector
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
cu = ob.data
n = len(cu.points)
pos = np.zeros(n*3); cu.position_data.foreach_get('vector', pos); pos = pos.reshape(-1,3)
rad = np.zeros(n); cu.attributes['radius'].data.foreach_get('value', rad)
off = [c.first_point_index for c in cu.curves] + [n]
mode = sys.argv[sys.argv.index('--')+1]
a, b = 9000, 11600
if mode.startswith('scalp'): a, b = 0, 9000
if mode.startswith('nobangs'): a, b = 0, 1
if mode.startswith('bun'): a, b = 11600, 15100
if mode.startswith('fly'): a, b = 15100, len(cu.curves)
if mode.startswith('all'): a, b = 0, len(cu.curves)
strands = [pos[off[i]:off[i+1]] for i in range(a, b)]
radii = [rad[off[i]:off[i+1]] for i in range(a, b)]
print(mode, 'count', len(strands), 'radius', rad[off[a]:off[b]].min(), rad[off[a]:off[b]].max())
# print first bang strand
for s in strands[:3]:
    print(np.round(s, 4))
ob.hide_render = True
if 'nobun' in mode: bpy.data.objects['Mara_HairBun'].hide_render=True
c2 = bpy.data.hair_curves.new('sub')
c2.add_curves([len(s) for s in strands])
c2.position_data.foreach_set('vector', np.concatenate(strands).astype(np.float32).ravel())
r2 = c2.attributes.new('radius', 'FLOAT', 'POINT')
r2.data.foreach_set('value', np.concatenate(radii).astype(np.float32))
if 'prin' in mode:
    m=bpy.data.materials.new('prin'); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(0.02,0.4,0.02,1)
    c2.materials.append(m)
elif 'emit' in mode:
    m=bpy.data.materials.new('emit'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,1,0,1)
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    c2.materials.append(m)
else:
    c2.materials.append(cu.materials[0])
o = bpy.data.objects.new('sub', c2)
if mode.startswith('nobangs'): o.hide_render=True; bpy.context.scene.collection.objects.link(o)
if 'nobody' in mode: bpy.data.objects['Mara_Body'].hide_render=True
if 'noshell' in mode:
    bpy.data.objects['Mara_Hair'].hide_render = True
sc = bpy.context.scene
sc.render.engine='CYCLES'
if 'light' in mode:
    h=[n for n in cu.materials[0].node_tree.nodes if n.type=='BSDF_HAIR_PRINCIPLED'][0]
    h.inputs['Melanin'].default_value=0.0
    h.inputs['Tint'].default_value=(1,1,1,1)
if 'notrans' in mode:
    h=[n for n in cu.materials[0].node_tree.nodes if n.type=='BSDF_HAIR_PRINCIPLED'][0]
    h.inputs['Transmission'].default_value=0.0
if 'thick' in mode:
    sc.cycles_curves.shape='THICK'
    print('shape set thick'); sc.cycles.samples=24
sc.render.resolution_x=500; sc.render.resolution_y=560
c = Vector((0,-0.116,1.55)); cc = c + Vector((0,0,0.03))
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam); cam_d.lens=85
cam.location=cc+(Vector((0.85,0,0)) if 'side' in mode else Vector((0,-0.85,0))); cam.rotation_euler=(cc-cam.location).normalized().to_track_quat('-Z','Y').to_euler(); sc.camera=cam
def area(name, loc, energy, size, color):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (c - lo.location).normalized().to_track_quat('-Z', 'Y').to_euler()
area('key', c + Vector((0.9, -1.1, 0.7)), 90, 1.0, (1, 0.86, 0.72))
area('rim', c + Vector((-0.3, 1.0, 0.8)), 160, 0.7, (0.8, 0.88, 1))
w=bpy.data.worlds.new('w'); sc.world=w
sc.render.filepath=f'work/bangonly_{mode}.png'
bpy.ops.render.render(write_still=True)
