import bpy, sys, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
print('armatures',[a.name for a in arms])
a=arms[0]
print('bones',len(a.data.bones))
for side in 'lr':
    hb=a.data.bones.get(f'hand_{side}')
    print('hand',side, 'head', tuple(round(v,4) for v in hb.head_local), 'tail', tuple(round(v,4) for v in hb.tail_local))
    for f in ['thumb','index','middle','ring','pinky']:
        for j in (1,2,3):
            b=a.data.bones.get(f'{f}_0{j}_{side}')
            if not b: print('missing',f,j,side); continue
            m=b.matrix_local
            print(f'{b.name:14s} parent {b.parent.name:12s} head {tuple(round(v,4) for v in b.head_local)} len {b.length:.4f} axes x{tuple(round(v,2) for v in m.col[0][:3])} y{tuple(round(v,2) for v in m.col[1][:3])} z{tuple(round(v,2) for v in m.col[2][:3])}')
