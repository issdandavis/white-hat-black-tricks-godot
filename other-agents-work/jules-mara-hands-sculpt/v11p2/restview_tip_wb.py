import bpy, sys, numpy as np, math
from mathutils import Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
A_ = sys.argv[sys.argv.index('--')+1:]
blend, out = A_[0], A_[1]
bpy.ops.wm.open_mainfile(filepath=blend)
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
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
print('REST', np.round(c,3), 'fwd', np.round(fwd,2), 'palm', np.round(palm,2))
for o in bpy.data.objects:
    if '_nail_' in o.name.lower() or o.name=='Icosphere': o.hide_render=True
sc = bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'
sc.display.shading.show_cavity=True
sc.display.shading.cavity_type='BOTH'
sc.display.shading.curvature_ridge_factor=2.0
sc.display.shading.cavity_valley_factor=2.0; sc.render.resolution_x=960; sc.render.resolution_y=640
sc.view_settings.view_transform='AgX'
look = Vector(c)
def light(loc, energy, size=0.5, color=(1,1,1)):
    ld = bpy.data.lights.new('L','AREA'); ld.energy=energy; ld.size=size; ld.color=color
    lo = bpy.data.objects.new('L', ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (look-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light(look+Vector((1.2,-1.8,1.35)),250,1.5,(1.0,0.95,0.88))
light(look+Vector((-1.6,-1.2,0.75)),90,1.5,(0.85,0.9,1.0))
light(look+Vector((0,1.5,1.35)),120,1.0)
w = bpy.data.worlds.new('w'); w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.25,0.27,0.3,1)
w.node_tree.nodes['Background'].inputs[1].default_value=0.6
sc.world = w
look = Vector(c + fwd*float(__import__('os').environ.get('LOOKF','0')))
views = {'tippalm': palm*0.16 + fwd*0.30, 'tippalm2': palm*0.25 + fwd*0.20, 'XX': palm*0.35, 'palm': palm*0.35, 'dorsal': -palm*0.35, 'palm34': palm*0.25 - acr*0.18 + fwd*0.12, 'side': acr*0.35 + palm*0.05}
for nm, d in views.items():
    cd = bpy.data.cameras.new('cam'); cd.lens=float(__import__('os').environ.get('LENS','70'))
    co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co)
    co.location = look + Vector(d)
    upv = fwd if abs(np.dot(unit(d), fwd)) < 0.9 else palm
    co.rotation_euler = (look-co.location).to_track_quat('-Z','Y').to_euler()
    sc.camera = co
    if nm=='XX': continue
    sc.render.filepath = f'{out}_{nm}.png'
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
