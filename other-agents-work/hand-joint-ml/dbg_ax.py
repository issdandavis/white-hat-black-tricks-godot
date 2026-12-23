import bpy, sys, json, math
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
rm=RigMap(a)
B=a.data.bones
for f in ['index','middle']:
    n2=f'{f}_02_l'; n3=f'{f}_03_l'
    y2=B[n2].matrix_local.col[1].to_3d().normalized(); y3=B[n3].matrix_local.col[1].to_3d().normalized()
    x3=B[n3].matrix_local.col[0].to_3d().normalized()
    print(f, 'angle between 02 and 03 bone dir', round(math.degrees(y2.angle(y3)),1), 'x3 . (y2 x y3)', round(x3.dot(y2.cross(y3).normalized()),2))
    rm.reset(); rm.set_local(f'{f}_02_l', 40,0,0)
    # direction of distal bone in pose
    pb=a.pose.bones
    for d in [0,20]:
        rm.set_local(n3, d,0,0)
        v=(pb[n3].tail-pb[n3].head).normalized()
        print('   dip rot',d,'distal dir', tuple(round(c,2) for c in v), 'mid dir', tuple(round(c,2) for c in (pb[n2].tail-pb[n2].head).normalized()))
