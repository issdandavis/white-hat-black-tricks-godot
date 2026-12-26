import bpy, sys, math
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.import_scene.gltf(filepath=a[0]); who=a[1]
dg=bpy.context.evaluated_depsgraph_get()
o=bpy.data.objects[f'{who}_Eye_L']; eo=o.evaluated_get(dg); me=eo.to_mesh()
uv=me.uv_layers.active.data
V=np.array([tuple(eo.matrix_world@v.co) for v in me.vertices])
c=V.mean(0)
R=np.linalg.norm(V-c,axis=1)
print('radius mean',R.mean(),'min',R.min(),'max',R.max(), 'nv', len(V))
# other eye
o2=bpy.data.objects[f'{who}_Eye_R']; eo2=o2.evaluated_get(dg); me2=eo2.to_mesh()
V2=np.array([tuple(eo2.matrix_world@v.co) for v in me2.vertices]); c2=V2.mean(0)
right=c-c2; right/=np.linalg.norm(right)
up=np.array([0,0,1.0]); fwd=np.cross(right,up); 
# face forward guess: eye front is direction from head center
print('right',right)
rows=[]
for p in me.polygons:
    for li in p.loop_indices:
        vi=me.loops[li].vertex_index
        d=(V[vi]-c); d/=np.linalg.norm(d)
        rows.append((d, tuple(uv[li].uv)))
# bin by angle from -Y axis? print samples
for target,name in [((0,-1,0),'minusY'),((0,1,0),'plusY'),(tuple(right),'right'),(tuple(-right),'left'),((0,0,1),'up'),((0,0,-1),'down')]:
    t=np.array(target)
    best=max(rows,key=lambda r: np.dot(r[0],t))
    print(name, 'dir', best[0].round(3), 'uv', np.round(best[1],3))
# unique uv v vs angle
