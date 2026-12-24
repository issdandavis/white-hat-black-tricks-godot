import bpy, sys, numpy as np
from mathutils import Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
A_=sys.argv[sys.argv.index('--')+1:]
blend,out=A_[0],A_[1]
bpy.ops.wm.open_mainfile(filepath=blend)
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.show_cavity=True
sc.render.resolution_x=800; sc.render.resolution_y=800
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
for o in bpy.data.objects:
    if o.type=='MESH': o.show_wire=True; o.show_all_edges=True; o.color=(0.8,0.78,0.75,1)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for pb in arm.pose.bones: pb.matrix_basis.identity()
if arm.animation_data: arm.animation_data.action=None
bpy.context.view_layer.update()
HF=HandFrame(arm,'r')
ch=HF.chains['middle']
tip=arm.matrix_world @ arm.pose.bones['middle_03_r'].tail
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
cam.type='ORTHO'; cam.ortho_scale=0.05
dn=Vector(HF.dorsal_n)
fwd=Vector((ch[3]-ch[2])/np.linalg.norm(ch[3]-ch[2]))
lat=fwd.cross(dn)
for nm,d in {'palm':-dn,'side':lat,'tip':fwd}.items():
    co.location=tip+d*0.2 - fwd*0.012
    co.rotation_euler=(tip-fwd*0.012-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}_{nm}.png'
    bpy.ops.render.render(write_still=True)
