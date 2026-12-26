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
# split curves by group into separate objects with emission colors
n = len(cu.points)
pos = np.zeros(n*3); cu.position_data.foreach_get('vector', pos); pos=pos.reshape(-1,3)
off = [c.first_point_index for c in cu.curves] + [n]
nb=2600; groups = [('scalp',0,9000,(1,0,0)), ('bangs',9000,9000+nb,(0,1,0)), ('bun',9000+nb,12500+nb,(0,0,1)), ('fly',12500+nb,len(cu.curves),(1,1,0))]
ob.hide_render = True
for name,a,b,col in groups:
    strands=[pos[off[i]:off[i+1]] for i in range(a,b)]
    c2 = bpy.data.hair_curves.new(name)
    c2.add_curves([len(s) for s in strands])
    c2.position_data.foreach_set('vector', np.concatenate(strands).astype(np.float32).ravel())
    rad=c2.attributes.new('radius','FLOAT','POINT')
    rad.data.foreach_set('value', np.full(sum(len(s) for s in strands), 0.0006, dtype=np.float32))
    m=bpy.data.materials.new('e'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1)
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    c2.materials.append(m)
    o=bpy.data.objects.new(name,c2); bpy.context.scene.collection.objects.link(o)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16
sc.render.resolution_x=500; sc.render.resolution_y=560
c=Vector((0,-0.116,1.55)); c2=c+Vector((0,0,0.03))
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam); cam_d.lens=85
cam.location=c2+Vector((0,-0.85,0)); cam.rotation_euler=(c2-cam.location).normalized().to_track_quat('-Z','Y').to_euler(); sc.camera=cam
w=bpy.data.worlds.new('w'); sc.world=w
sc.view_settings.view_transform='Standard'
sc.render.filepath='work/bd3_groups_t4.png'
bpy.ops.render.render(write_still=True)
