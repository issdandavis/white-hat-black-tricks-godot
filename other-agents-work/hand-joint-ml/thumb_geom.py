import bpy, sys, math
from mathutils import Vector, Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
B=a.data.bones
H=lambda n: B[n].head_local.copy()
T=lambda n: B[n].tail_local.copy()
def ang(u,v): return math.degrees(u.angle(v))
for side in 'lr':
    wrist=H(f'hand_{side}')
    idx=H(f'index_01_{side}'); mid=H(f'middle_01_{side}'); pky=H(f'pinky_01_{side}')
    y=(mid-wrist).normalized()
    x=idx-pky; x=(x-x.dot(y)*y).normalized()
    z=x.cross(y); zp=z*(1 if (H(f'thumb_01_{side}')-wrist).dot(z)>0 else -1)
    names=[f'thumb_0{j}_{side}' for j in (1,2,3)]
    pts=[H(n) for n in names]+[T(names[-1])]
    segs=[(pts[i+1]-pts[i]).normalized() for i in range(3)]
    print(side, 'thumb bend mcp', round(ang(segs[0],segs[1]),1), 'ip', round(ang(segs[1],segs[2]),1))
    mt=segs[0]
    print('  metacarpal palmar', round(math.degrees(math.asin(max(-1,min(1,mt.dot(zp))))),1), 'across', round(math.degrees(math.atan2(mt.dot(x), mt.dot(y))),1), 'angle to palm axis', round(ang(mt, (mid-wrist)),1))
    # also cmc: direction wrist->thumb base? use thumb_01 head to thumb_02 head
    tip=T(names[-1])
    for j,n in enumerate(names):
        b=B[n]
        res=[]
        for axis_i,lab in [(0,'X'),(2,'Z')]:
            ax=b.matrix_local.col[axis_i].to_3d().normalized()
            q=Quaternion(ax, math.radians(15))
            tip2=b.head_local + q@(tip-b.head_local)
            d=tip2-tip
            res.append(f'+15{lab}: palm {d.dot(zp)*1000:.1f}mm idxside {d.dot(x)*1000:.1f}mm along {d.dot(y)*1000:.1f}mm')
        print('  ',n,' | '.join(res))
    # index tip position relative
    print('  index tip', tuple(round(v,3) for v in T(f'index_03_{side}')), 'thumb tip', tuple(round(v,3) for v in tip))
