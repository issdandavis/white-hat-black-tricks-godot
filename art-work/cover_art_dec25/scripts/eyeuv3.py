import bpy, sys, math
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.import_scene.gltf(filepath=a[0]); who=a[1]
dg=bpy.context.evaluated_depsgraph_get()
o=bpy.data.objects[f'{who}_Eye_L']; eo=o.evaluated_get(dg); me=eo.to_mesh()
uv=me.uv_layers.active.data
V=np.array([tuple(eo.matrix_world@v.co) for v in me.vertices]); c=V.mean(0)
o2=bpy.data.objects[f'{who}_Eye_R']; c2=np.array([tuple(o2.evaluated_get(dg).matrix_world@v.co) for v in o2.evaluated_get(dg).to_mesh().vertices]).mean(0)
right=c-c2; right/=np.linalg.norm(right)
rig=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
eb=rig.pose.bones['eye.L']
fwd=np.array(rig.matrix_world@eb.tail)-np.array(rig.matrix_world@eb.head); fwd/=np.linalg.norm(fwd)
up=np.cross(right,fwd); up/=np.linalg.norm(up)
print('fwd',fwd.round(3),'up',up.round(3))
pts={}
for p in me.polygons:
    for li in p.loop_indices:
        vi=me.loops[li].vertex_index
        d=(V[vi]-c); d/=np.linalg.norm(d)
        pts[vi]=(d, np.array(uv[li].uv))
# for rings of angle from fwd, report uv
arr=[(math.degrees(math.acos(max(-1,min(1,np.dot(d,fwd))))), d, u) for d,u in pts.values()]
for ang in [0,10,20,30,40,60,90,120]:
    sel=sorted([a for a in arr if abs(a[0]-ang)<4], key=lambda a: math.atan2(np.dot(a[1],up), np.dot(a[1],right)))
    print('ang',ang,'n',len(sel), [(round(math.degrees(math.atan2(np.dot(a[1],up), np.dot(a[1],right)))), a[2].round(3).tolist()) for a in sel[::max(1,len(sel)//8)]])
