import bpy, sys, numpy as np, bmesh
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
A_=sys.argv[sys.argv.index('--')+1:]
blend,out=A_[0],A_[1]; TH=float(A_[2]) if len(A_)>2 else 30
bpy.ops.wm.open_mainfile(filepath=blend)
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for pb in arm.pose.bones: pb.matrix_basis.identity()
if arm.animation_data: arm.animation_data.action=None
bpy.context.view_layer.update()
me=body.data
bm=bmesh.new(); bm.from_mesh(me)
sharp=[e for e in bm.edges if len(e.link_faces)==2 and np.degrees(e.calc_face_angle(0))>TH]
print('sharp edges', len(sharp))
cu=bpy.data.curves.new('sh','CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.00035
for e in sharp:
    sp=cu.splines.new('POLY'); sp.points.add(1)
    for k,v in enumerate(e.verts):
        w=body.matrix_world @ v.co; sp.points[k].co=(w.x,w.y,w.z,1)
o=bpy.data.objects.new('sh',cu); bpy.context.scene.collection.objects.link(o)
m=bpy.data.materials.new('red'); m.diffuse_color=(1,0,0,1); cu.materials.append(m)
for ob in bpy.data.objects:
    if '_nail_' in ob.name.lower(): ob.hide_render=True
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'
sc.render.resolution_x=900; sc.render.resolution_y=700
HF=HandFrame(arm,'r')
from mathutils import Vector
ch=HF.chains['middle']; tip=Vector(ch[3])
c=Vector((ch[1]+ch[3])/2)
dn=Vector(HF.dorsal_n)
fwd=Vector((ch[3]-ch[2])/np.linalg.norm(ch[3]-ch[2]))
lat=fwd.cross(dn)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
cam.type='ORTHO'; cam.ortho_scale=0.13
for nm,d in {'palm':-dn,'dorsal':dn,'side':lat}.items():
    co.location=c+d*0.3
    co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{out}_{nm}.png'; bpy.ops.render.render(write_still=True)
