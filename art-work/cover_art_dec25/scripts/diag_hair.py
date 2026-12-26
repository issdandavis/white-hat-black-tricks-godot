import bpy, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
who=a[1]
bpy.ops.import_scene.gltf(filepath=a[0])
if 'Icosphere' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Icosphere'])
mode=a[3]
for o in bpy.data.objects:
    if 'HairCards' in o.name and mode in ('nocards','shell'): o.hide_render=True
    if mode=='shell' and not any(k in o.name for k in ('Hair','Body','Cap')): o.hide_render=True
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True
sc.render.resolution_x=600; sc.render.resolution_y=600
eyes=[o for o in bpy.data.objects if o.type=='MESH' and 'Eye_' in o.name]
dg=bpy.context.evaluated_depsgraph_get()
cs=[]
for o in eyes:
    eo=o.evaluated_get(dg); me=eo.to_mesh()
    cs.append(sum((eo.matrix_world@v.co for v in me.vertices),Vector())/len(me.vertices))
c=sum(cs,Vector())/len(cs)
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
eb=rig.pose.bones['eye.L']
fwd=(rig.matrix_world@eb.tail)-(rig.matrix_world@eb.head); fwd.z=0; fwd.normalize()
side=Vector((-fwd.y,fwd.x,0))
view={'front':fwd, 'side':side, 'back':-fwd, 'tq':(fwd+side).normalized(), 'top':(fwd*0.6+Vector((0,0,1))).normalized()}[a[4]]
cam_d=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_d); sc.collection.objects.link(cam)
cam_d.lens=70
c2=c+Vector((0,0,0.03))
cam.location=c2+view*0.8
cam.rotation_euler=(c2-cam.location).normalized().to_track_quat('-Z','Y').to_euler()
sc.camera=cam
def area(name, loc, energy, size, color=(1,1,1)):
    ld=bpy.data.lights.new(name,'AREA'); ld.energy=energy; ld.size=size; ld.color=color
    lo=bpy.data.objects.new(name,ld); sc.collection.objects.link(lo); lo.location=loc
    lo.rotation_euler=(c-lo.location).normalized().to_track_quat('-Z','Y').to_euler()
area('key', c+fwd*1.2+side*0.9+Vector((0,0,0.8)), 120, 1.2, (1,0.85,0.7))
area('fill', c+fwd*1.2-side*1.0+Vector((0,0,0.2)), 30, 1.5, (0.8,0.87,1))
area('rim', c-fwd*1.0+side*0.6+Vector((0,0,0.9)), 150, 0.8, (1,0.8,0.6))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.35,0.4,0.5,1)
sc.render.filepath=a[2]
bpy.ops.render.render(write_still=True)
