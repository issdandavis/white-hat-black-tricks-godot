import bpy, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.import_scene.gltf(filepath=a[0]); who=a[1]
if 'Icosphere' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Icosphere'])
rig=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
if rig.animation_data: rig.animation_data.action=None
for b in rig.pose.bones:
    b.rotation_mode='QUATERNION'
    b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0); b.scale=(1,1,1)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def center(nm):
    o=bpy.data.objects[nm]; eo=o.evaluated_get(dg); me=eo.to_mesh()
    return sum((eo.matrix_world@v.co for v in me.vertices),Vector())/len(me.vertices)
cL=center(f'{who}_Eye_L'); cR=center(f'{who}_Eye_R'); c=(cL+cR)/2
mo=center(f'{who}_Mouth')
print('eyes', tuple(round(x,3) for x in c), 'mouth', tuple(round(x,3) for x in mo), 'sep', round((cL-cR).length,4))
right=(cL-cR).normalized()
up=Vector((0,0,1))
fwd=up.cross(right).normalized()
# forward should point from mouth? mouth is in front of eye plane slightly; use nose: pick body vertex furthest along candidate
print('right',tuple(round(x,3) for x in right),'fwdcand',tuple(round(x,3) for x in fwd))
body=bpy.data.objects[f'{who}_Body']; eo=body.evaluated_get(dg); me=eo.to_mesh()
P=[eo.matrix_world@v.co for v in me.vertices]
head=[p for p in P if (p-c).length<0.13]
fa=max(head,key=lambda p:(p-c).dot(fwd)); fb=max(head,key=lambda p:(p-c).dot(-fwd))
print('extent +cand', round((fa-c).dot(fwd),3), '-cand', round((fb-c).dot(-fwd),3))
# full body bounds
allp=[]
for o in bpy.data.objects:
    if o.type=='MESH':
        eo=o.evaluated_get(dg)
        allp += [eo.matrix_world@Vector(bb) for bb in eo.bound_box]
print('bounds', tuple(round(min(p[i] for p in allp),3) for i in range(3)), tuple(round(max(p[i] for p in allp),3) for i in range(3)))
# render front
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True
sc.render.resolution_x=500; sc.render.resolution_y=650
f=fwd if (fa-c).dot(fwd) > (fb-c).dot(-fwd) else -fwd
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam)
cam_d.lens=60
t=c+Vector((0,0,-0.25))
cam.location=t+f*2.2
cam.rotation_euler=(t-cam.location).normalized().to_track_quat('-Z','Y').to_euler()
sc.camera=cam
ld=bpy.data.lights.new('k','SUN'); ld.energy=3
lo=bpy.data.objects.new('k',ld); sc.collection.objects.link(lo); lo.rotation_euler=(0.8,0.2,0.5)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.4,0.45,0.5,1)
sc.render.filepath=a[2]
bpy.ops.render.render(write_still=True)
