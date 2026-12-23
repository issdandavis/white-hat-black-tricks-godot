import bpy, sys, math, itertools
from mathutils import Vector, Quaternion, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
B=a.data.bones
H=lambda n: B[n].head_local.copy()
def frame(side):
    wrist=H(f'hand_{side}')
    idx=H(f'index_01_{side}'); mid=H(f'middle_01_{side}'); pky=H(f'pinky_01_{side}')
    y=(mid-wrist).normalized()
    x=idx-pky; x=(x-x.dot(y)*y).normalized()
    z=x.cross(y); zp=z*(1 if (H(f'thumb_01_{side}')-wrist).dot(z)>0 else -1)
    return x,y,zp
def measure(side):
    x,y,zp=frame(side)
    pb=a.pose.bones
    P=lambda n: pb[n].head.copy()
    names=[f'thumb_0{j}_{side}' for j in (1,2,3)]
    pts=[P(n) for n in names]+[pb[names[-1]].tail.copy()]
    segs=[(pts[i+1]-pts[i]).normalized() for i in range(3)]
    mt=segs[0]
    return dict(mcp=math.degrees(segs[0].angle(segs[1])), ip=math.degrees(segs[1].angle(segs[2])),
                palmar=math.degrees(math.asin(max(-1,min(1,mt.dot(zp))))), across=math.degrees(math.atan2(mt.dot(x), mt.dot(y))))
def setrot(name, rx=0, ry=0, rz=0):
    b=a.pose.bones[name]; b.rotation_mode='QUATERNION'
    b.rotation_quaternion=Euler((math.radians(rx),math.radians(ry),math.radians(rz)),'XYZ').to_quaternion()
def reset():
    for b in a.pose.bones:
        b.rotation_mode='QUATERNION'; b.rotation_quaternion=Quaternion()
    bpy.context.view_layer.update()
for side in 'lr':
    reset(); base=measure(side)
    print(side,'base',{k:round(v,1) for k,v in base.items()})
    for j in (1,2,3):
        for ax in 'xyz':
            for d in (-15,15):
                reset()
                setrot(f'thumb_0{j}_{side}', **{'r'+ax:d})
                bpy.context.view_layer.update()
                m=measure(side)
                diff={k:round(m[k]-base[k],1) for k in base}
                print(f'  thumb_0{j}_{side} {d:+d}{ax}: delta {diff}')
