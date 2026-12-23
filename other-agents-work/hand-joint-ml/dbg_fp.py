import bpy, sys, json, math
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
pb=a.pose.bones
def fp_angles(f, side):
    names=[f'{f}_0{j}_{side}' for j in (1,2,3)]
    pts=[pb[n].head.copy() for n in names]+[pb[names[-1]].tail.copy()]
    wrist=pb[f'hand_{side}'].head.copy()
    meta=(pts[0]-wrist).normalized()
    s=[(pts[i+1]-pts[i]).normalized() for i in range(3)]
    def sang(u,v,n):
        return math.degrees(math.atan2(u.cross(v).dot(n), u.dot(v)))
    n_pip=s[0].cross(s[1])
    # pip signed around axis defined by local x of bone 02
    x2=pb[names[1]].matrix.to_3x3().col[0].normalized()
    x3=pb[names[2]].matrix.to_3x3().col[0].normalized()
    x1=pb[names[0]].matrix.to_3x3().col[0].normalized()
    pip=sang(s[0],s[1],x2)
    dip=sang(s[1],s[2],x3)
    mcp=sang(meta,s[0],x1)
    return mcp,pip,dip
rm=RigMap(a)
for side in 'lr':
  for f in ['index','middle','ring','pinky']:
    rm.reset()
    print(side,f,'rest fp', [round(v,1) for v in fp_angles(f,side)], 'palm-plane', [round(v,1) for v in rm.measure(side)[f]['flex']])
    for d in (20,):
        rm.set_local(f'{f}_03_{side}', d,0,0); print('    dip +20 ->', [round(v,1) for v in fp_angles(f,side)])
    rm.reset(); rm.set_local(f'{f}_02_{side}', 50,0,0); rm.set_local(f'{f}_01_{side}', 40,0,0)
    print('    curled rest dip', [round(v,1) for v in fp_angles(f,side)])
    rm.set_local(f'{f}_03_{side}', 20,0,0); print('    curled dip +20 ->', [round(v,1) for v in fp_angles(f,side)])
