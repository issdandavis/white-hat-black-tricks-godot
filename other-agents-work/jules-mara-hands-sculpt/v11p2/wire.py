import bpy, os
from mathutils import Vector
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.show_cavity=True
sc.display.shading.wireframe_color_type='THEME'
sc.render.resolution_x=900; sc.render.resolution_y=900
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
body.show_wire=True; body.show_all_edges=True
for o in bpy.data.objects:
    if o.type=='MESH': o.show_wire=True
for o in bpy.data.objects:
    if o.type=='MESH': o.color=(0.8,0.78,0.75,1)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
# locate right hand fingertips
h=arm.pose.bones.get('middle_03_r') or arm.pose.bones.get('hand_r')
print([b.name for b in arm.pose.bones if b.name.endswith('_r') and ('middle' in b.name or b.name.startswith('hand'))])
p=arm.matrix_world @ h.tail
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
cam.type='ORTHO'; cam.ortho_scale=0.16
co.location=p+Vector((0,0,-0.4)); co.rotation_euler=(3.14159,0,0)
sc.render.filepath=os.environ['WO']
bpy.ops.render.render(write_still=True)
