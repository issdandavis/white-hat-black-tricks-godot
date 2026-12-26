import bpy, sys
from mathutils import Vector
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
import mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = mara_hair.build_mara_hair()
mode = sys.argv[sys.argv.index('--')+1]
m = ob.data.materials[0]
if mode == 'diffuse':
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfDiffuse')
    d.inputs['Color'].default_value = (0.8, 0.02, 0.02, 1)
    nt.links.new(d.outputs[0], out.inputs['Surface'])
elif mode == 'melanin':
    h = [n for n in m.node_tree.nodes if n.type=='BSDF_HAIR_PRINCIPLED'][0]
    h.parametrization = 'MELANIN'; h.inputs['Melanin'].default_value = 1.0
elif mode == 'thick':
    r = ob.data.attributes['radius']
    vals = np.zeros(len(ob.data.points)); r.data.foreach_get('value', vals)
    r.data.foreach_set('value', vals*8)
sc = bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16
sc.render.resolution_x=350; sc.render.resolution_y=400
c = Vector((0,-0.116,1.55))
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam); cam_d.lens=85
cam.location=c+Vector((0,-0.85,0.03)); cam.rotation_euler=(c+Vector((0,0,0.03))-cam.location).normalized().to_track_quat('-Z','Y').to_euler(); sc.camera=cam
ld=bpy.data.lights.new('k','AREA'); ld.energy=90; ld.size=1
lo=bpy.data.objects.new('k',ld); sc.collection.objects.link(lo); lo.location=c+Vector((0.9,-1.1,0.7)); lo.rotation_euler=(c-lo.location).normalized().to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w
sc.render.filepath=f'work/hd3_{mode}.png'
bpy.ops.render.render(write_still=True)
