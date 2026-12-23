import bpy, sys, json, math
from mathutils import Vector, Quaternion
args=sys.argv[sys.argv.index('--')+1:]
libpath, outprefix = args[0], args[1]
L=json.load(open(libpath))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=L['source_mesh'])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
a.animation_data_clear()
for _o in bpy.data.objects:
    if _o.animation_data: _o.animation_data_clear()
bpy.context.scene.frame_set(0)
for b in a.pose.bones:
    b.rotation_mode='QUATERNION'
    b.matrix_basis.identity()
bpy.context.view_layer.update()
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
cam_data.lens=70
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
        direction=(c-loc).normalized()
        cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=f'{outprefix}_{pn}_{view}.png'
        bpy.ops.render.render(write_still=True)
        # crop around the right hand using projected bone positions
        from bpy_extras.object_utils import world_to_camera_view
        pts=[]
        for f in ['thumb','index','middle','ring','pinky']:
            for j in (1,2,3):
                pb=a.pose.bones[f'{f}_0{j}_{side}']
                pts += [a.matrix_world @ pb.head, a.matrix_world @ pb.tail]
        pts.append(a.matrix_world @ a.pose.bones[f'hand_{side}'].head)
        uv=[world_to_camera_view(scene, cam, p) for p in pts]
        W,H=scene.render.resolution_x, scene.render.resolution_y
        xs=[u.x*W for u in uv]; ys=[(1-u.y)*H for u in uv]
        img=bpy.data.images.load(scene.render.filepath)
        import numpy as np
        arr=np.array(img.pixels[:]).reshape(H, W, img.channels)[::-1]
        cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2; half=max(max(xs)-min(xs), max(ys)-min(ys))*0.5+28
        x0=int(max(0,cx-half)); x1=int(min(W,cx+half)); y0=int(max(0,cy-half)); y1=int(min(H,cy+half))
        crop=arr[y0:y1, x0:x1, :]
        out=bpy.data.images.new('crop', crop.shape[1], crop.shape[0], alpha=(img.channels==4))
        out.pixels=crop[::-1].ravel().tolist()
        out.filepath_raw=scene.render.filepath; out.file_format='PNG'; out.save()
        bpy.data.images.remove(img)
print('done')
