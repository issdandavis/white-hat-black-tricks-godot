import bpy, sys, math, json
from mathutils import Vector, Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
B=a.data.bones
def head(n): return B[n].head_local.copy()
def tail(n): return B[n].tail_local.copy()
out={}
for side in 'lr':
    wrist=head(f'hand_{side}')
    idx=head(f'index_01_{side}'); mid=head(f'middle_01_{side}'); pky=head(f'pinky_01_{side}')
    y=(mid-wrist).normalized()
    x=idx-pky; x=(x-x.dot(y)*y).normalized()
    z=x.cross(y)
    th=head(f'thumb_01_{side}')
    palm_sign = 1 if (th-wrist).dot(z)>0 else -1
    zp=z*palm_sign
    print(side,'palm normal (thumb side)', tuple(round(v,2) for v in zp))
    for f in ['index','middle','ring','pinky']:
        names=[f'{f}_0{j}_{side}' for j in (1,2,3)]
        pts=[head(n) for n in names]+[tail(names[-1])]
        meta=(pts[0]-wrist).normalized()
        segs=[(pts[i+1]-pts[i]).normalized() for i in range(3)]
        def flex(ref,v):
            n=ref.cross(zp)
            if n.length<1e-6: return None
            n.normalize()
            v2=(v-v.dot(n)*n).normalized()
            return math.degrees(math.atan2(v2.dot(zp), v2.dot(ref)))
        angs=[flex(meta,segs[0]), flex(segs[0],segs[1]), flex(segs[1],segs[2])]
        tests=[]
        for j,n in enumerate(names):
            b=B[n]
            ax=b.matrix_local.col[0].to_3d().normalized()
            tip=tail(names[-1])
            q=Quaternion(ax, math.radians(20))
            tip2=b.head_local + q@(tip-b.head_local)
            d=tip2-tip
            tests.append(round(d.dot(zp)*1000,2))
        pp=segs[0]-segs[0].dot(zp)*zp
        spread=math.degrees(math.atan2(pp.normalized().dot(x), pp.normalized().dot(y)))
        b=B[names[0]]; ax=b.matrix_local.col[2].to_3d().normalized()
        tip=tail(names[-1]); q=Quaternion(ax, math.radians(10))
        tip2=b.head_local + q@(tip-b.head_local)
        dz=(tip2-tip).dot(x)*1000
        print(f' {f:7s} rest flex mcp/pip/dip {[round(v,1) for v in angs]} spread {spread:.1f} | +20X tip move to palm(mm) {tests} | +10Z tip move toward index(mm) {dz:.2f}')
