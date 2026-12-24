import bpy, sys
from mathutils import Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
A_ = sys.argv[sys.argv.index('--')+1:]
blend, out = A_[0], A_[1]
bpy.ops.wm.open_mainfile(filepath=blend)
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for pb in arm.pose.bones: pb.matrix_basis.identity()
if arm.animation_data: arm.animation_data.action = None
bpy.context.view_layer.update()
ax = HandAxes(arm, 'r')
A = arm.matrix_world; B = arm.data.bones
h = lambda n: npv(A @ B[n].head_local); t = lambda n: npv(A @ B[n].tail_local)
fwd = unit(h('middle_01_r') - h('hand_r'))
acr = unit(h('index_01_r') - h('pinky_01_r'))
n = unit(np.cross(fwd, acr)); pc = (h('hand_r') + h('middle_01_r'))*0.5
palm = n*np.sign((t('thumb_03_r')-pc).dot(n))
c = (h('middle_01_r') + t('middle_03_r'))*0.5
# normal material
m=bpy.data.materials.new('nrm'); m.use_nodes=True
nt=m.node_tree; nt.nodes.clear()
g=nt.nodes.new('ShaderNodeNewGeometry'); vc=nt.nodes.new('ShaderNodeVectorMath'); vc.operation='MULTIPLY_ADD'
vc.inputs[1].default_value=(0.5,0.5,0.5); vc.inputs[2].default_value=(0.5,0.5,0.5)
e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(g.outputs['Normal'], vc.inputs[0]); nt.links.new(vc.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
for ob in bpy.data.objects:
    if ob.type=='MESH':
        ob.data.materials.clear(); ob.data.materials.append(m)
        for p in ob.data.polygons: p.material_index=0
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=960; sc.render.resolution_y=640
sc.view_settings.view_transform='Standard'
look=Vector(c)
for nm,d in {'palm': palm*0.35, 'palm34': palm*0.25 - acr*0.18 + fwd*0.12}.items():
    cd=bpy.data.cameras.new('cam'); cd.lens=70
    co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co
    co.location=look+Vector(d); co.rotation_euler=(look-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}_{nm}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
