import bpy, sys, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.import_scene.gltf(filepath=a[0])
who=a[1]
if 'Icosphere' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Icosphere'])
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=True
sc.render.resolution_x=700; sc.render.resolution_y=800
sc.view_settings.view_transform='AgX'
# head center from eyes
eyes=[o for o in bpy.data.objects if o.type=='MESH' and 'Eye_' in o.name]
dg=bpy.context.evaluated_depsgraph_get()
cs=[]
for o in eyes:
    eo=o.evaluated_get(dg); me=eo.to_mesh()
    cs.append(sum((eo.matrix_world@v.co for v in me.vertices),Vector())/len(me.vertices))
c=sum(cs,Vector())/len(cs)
print('EYECENTER', tuple(round(x,4) for x in c), 'sep', (cs[0]-cs[1]).length)
# facing: eye bones tail direction
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
eb=rig.pose.bones['eye.L']
fwd=(rig.matrix_world@eb.tail)-(rig.matrix_world@eb.head)
print('EYEFWD', tuple(round(x,3) for x in fwd.normalized()))
fwd.z=0; fwd.normalize()
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam)
cam_d.lens=85
cam.location=c+fwd*0.75+Vector((0,0,0.01))
d=(c-cam.location).normalized()
cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.camera=cam
# lights
def area(name, loc, energy, size, color=(1,1,1)):
    ld=bpy.data.lights.new(name,'AREA'); ld.energy=energy; ld.size=size; ld.color=color
    lo=bpy.data.objects.new(name,ld); sc.collection.objects.link(lo); lo.location=loc
    lo.rotation_euler=(c-lo.location).normalized().to_track_quat('-Z','Y').to_euler()
side=Vector((-fwd.y,fwd.x,0))
area('key', c+fwd*1.2+side*0.9+Vector((0,0,0.8)), 120, 1.2, (1,0.85,0.7))
area('fill', c+fwd*1.2-side*1.0+Vector((0,0,0.2)), 30, 1.5, (0.8,0.87,1))
area('rim', c-fwd*1.0+side*0.6+Vector((0,0,0.9)), 150, 0.8, (1,0.8,0.6))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.35,0.4,0.5,1)
w.node_tree.nodes['Background'].inputs[1].default_value=0.6
sc.render.filepath=a[2]
bpy.ops.render.render(write_still=True)
