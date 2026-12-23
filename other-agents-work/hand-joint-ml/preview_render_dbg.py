import bpy, sys, json, math
from mathutils import Vector, Quaternion
args=sys.argv[sys.argv.index('--')+1:]
libpath, outprefix = args[0], args[1]
L=json.load(open(libpath))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=L['source_mesh'])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('Icosphere') or o.name.startswith('Cube') or o.name.startswith('Sphere')):
        o.hide_render=True
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='TEXTURE'
scene.render.resolution_x=420; scene.render.resolution_y=420
world=bpy.data.worlds.new('w'); scene.world=world; world.color=(0.25,0.27,0.3)
cam_data=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam', cam_data); scene.collection.objects.link(cam); scene.camera=cam
cam_data.lens=60
side='r'
def hand_frame():
    P=lambda n: (a.matrix_world @ a.pose.bones[n].head)
    wrist=P(f'hand_{side}')
    y=(P(f'middle_01_{side}')-wrist).normalized()
    x=P(f'index_01_{side}')-P(f'pinky_01_{side}'); x=(x-x.dot(y)*y).normalized()
    z=x.cross(y); zp=z*(1 if (P(f'thumb_01_{side}')-wrist).dot(z)>0 else -1)
    center=(wrist+P(f'middle_03_{side}'))/2
    return x,y,zp,center
poses=L['poses']
for pn in poses.keys():
    for b in a.pose.bones:
        b.rotation_mode='QUATERNION'; b.rotation_quaternion=Quaternion()
    for bn, r in poses[pn]['bones'].items():
        q=r['quat_xyzw']
        pb=a.pose.bones.get(bn)
        if pb: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Quaternion((q[3],q[0],q[1],q[2]))
    bpy.context.view_layer.update()
    x,y,zp,c=hand_frame()
    for view, d in [('palm', zp), ('side', -x), ('dorsal', -zp)]:
        loc=c+d*0.32
        cam.location=loc
        print('DBG', pn, view, tuple(round(v,3) for v in c), tuple(round(v,3) for v in loc), tuple(round(v,3) for v in d), scene.camera.name)
        direction=(c-loc).normalized()
        cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=f'{outprefix}_{pn}_{view}.png'
        bpy.ops.render.render(write_still=True)
print('done')
