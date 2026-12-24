import bpy, sys
import numpy as np
from collections import defaultdict, Counter
from mathutils import Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
from poselib import *
import numpy as np
A_ = sys.argv[sys.argv.index('--')+1:]
blend, out = A_[0], A_[1]
bpy.ops.wm.open_mainfile(filepath=blend)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
for pb in arm.pose.bones: pb.matrix_basis.identity()
if arm.animation_data: arm.animation_data.action=None
bpy.context.view_layer.update()
# split seam edges: boundary edges whose endpoints coincide with other boundary edges
ec=Counter(); 
for p in me.polygons:
    for ek in p.edge_keys: ec[tuple(sorted(ek))]+=1
basis=me.shape_keys.key_blocks[0]
pos=lambda i: np.array(basis.data[i].co)
groups=defaultdict(list)
for v in me.vertices: groups[tuple(round(c,5) for c in basis.data[v.index].co)].append(v.index)
splitv=set(i for g in groups.values() if len(g)>1 for i in g)
hv=set(hand_vert_indices(me))
print('split verts total', len(splitv), 'on hands', len(splitv & hv))
# colour attribute
ca = me.color_attributes.new('seamcol','FLOAT_COLOR','POINT')
for i in range(len(me.vertices)):
    ca.data[i].color = (1,0.05,0.02,1) if i in splitv else (0.75,0.75,0.75,1)
# mark seam edges as thin emission curves? points suffice
m=bpy.data.materials.new('vc'); m.use_nodes=True
nt=m.node_tree; bsdf=nt.nodes['Principled BSDF']
an=nt.nodes.new('ShaderNodeVertexColor'); an.layer_name='seamcol'
nt.links.new(an.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value=0.7
for o in bpy.data.objects:
    if o.type=='MESH':
        o.data.materials.clear(); o.data.materials.append(m)
        if o.data.color_attributes.get('seamcol') is None:
            c2=o.data.color_attributes.new('seamcol','FLOAT_COLOR','POINT')
            for d in c2.data: d.color=(0.75,0.75,0.75,1)
A = arm.matrix_world; B = arm.data.bones
h = lambda n: npv(A @ B[n].head_local); t = lambda n: npv(A @ B[n].tail_local)
fwd = unit(h('middle_01_r') - h('hand_r'))
acr = unit(h('index_01_r') - h('pinky_01_r'))
n = unit(np.cross(fwd, acr)); pc = (h('hand_r') + h('middle_01_r'))*0.5
palm = n*np.sign((t('thumb_03_r')-pc).dot(n))
c = (h('middle_01_r') + t('middle_03_r'))*0.5
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=960; sc.render.resolution_y=640
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.0; sc.world=w
look=Vector(c)
for nm,d in {'palm': palm*0.35, 'palm34': palm*0.25 - acr*0.18 + fwd*0.12, 'dorsal': -palm*0.35}.items():
    cd=bpy.data.cameras.new('cam'); cd.lens=70
    co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co
    co.location=look+Vector(d); co.rotation_euler=(look-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}_{nm}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
