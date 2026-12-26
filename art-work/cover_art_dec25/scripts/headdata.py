import bpy, sys, json
import numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.import_scene.gltf(filepath=a[0])
who=a[1]
dg=bpy.context.evaluated_depsgraph_get()
out={}
def ev(name):
    o=bpy.data.objects[name]; eo=o.evaluated_get(dg); me=eo.to_mesh()
    V=np.array([tuple(eo.matrix_world@v.co) for v in me.vertices])
    F=[tuple(p.vertices) for p in me.polygons]
    mats=[p.material_index for p in me.polygons]
    return o,eo,me,V,F,mats
body=f'{who}_Body'
o,eo,me,V,F,mats=ev(body)
print('body mats',[m.name for m in me.materials])
# head bone weights
gn={g.index:g.name for g in o.vertex_groups}
hw=np.zeros(len(o.data.vertices))
for i,v in enumerate(o.data.vertices):
    for g in v.groups:
        if gn.get(g.group) in ('head',):
            hw[i]=g.weight
print('head weighted verts', int((hw>0.5).sum()))
np.savez(a[2], V=V, F=np.array([f if len(f)==4 else f+(f[-1],) for f in F]), flen=np.array([len(f) for f in F]), mats=np.array(mats), hw=hw)
for nm in [x.name for x in bpy.data.objects if x.type=='MESH' and ('Hair' in x.name or 'Cap' in x.name or 'Eye' in x.name or 'Lash' in x.name)]:
    o2,eo2,me2,V2,F2,m2=ev(nm)
    print(nm, len(V2), 'bbox', np.round(V2.min(0),3), np.round(V2.max(0),3), 'islands?', len(F2))
# face landmarks: eyes centers, mouth
for nm in [f'{who}_Eye_L', f'{who}_Eye_R', f'{who}_Mouth']:
    o2,eo2,me2,V2,F2,m2=ev(nm)
    print(nm,'center',np.round(V2.mean(0),4))
rig=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
for bn in ['head','neck_01']:
    b=rig.pose.bones[bn]
    print(bn, np.round(rig.matrix_world@b.head,4), np.round(rig.matrix_world@b.tail,4))
# shape keys values
kb=o.data.shape_keys.key_blocks
print('sk nonzero', [(k.name,k.value) for k in kb if k.value!=0])
