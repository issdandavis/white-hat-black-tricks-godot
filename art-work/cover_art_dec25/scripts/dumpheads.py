import bpy, sys
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.import_scene.gltf(filepath=a[0]); who=a[1]
dg=bpy.context.evaluated_depsgraph_get()
data={}
for o in bpy.data.objects:
    if o.type!='MESH' or o.name=='Icosphere': continue
    eo=o.evaluated_get(dg); me=eo.to_mesh()
    V=np.array([tuple(eo.matrix_world@v.co) for v in me.vertices], dtype=np.float32)
    me.calc_loop_triangles()
    T=np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.int32)
    TM=np.array([t.material_index for t in me.loop_triangles], dtype=np.int32)
    data[o.name+'__V']=V; data[o.name+'__T']=T; data[o.name+'__TM']=TM
    if o.name==f'{who}_Body':
        gn={g.index:g.name for g in o.vertex_groups}
        W=np.zeros((len(o.data.vertices),3),dtype=np.float32)
        for i,v in enumerate(o.data.vertices):
            for g in v.groups:
                n=gn.get(g.group)
                if n=='head': W[i,0]=g.weight
                if n=='neck_01': W[i,1]=g.weight
        data['bodyweights']=W
        # uv
        uv=me.uv_layers.active.data
        UV=np.zeros((len(me.vertices),2),dtype=np.float32)
        for li,l in enumerate(me.loops):
            UV[l.vertex_index]=uv[li].uv
        data['bodyuv']=UV
rig=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
for b in rig.pose.bones:
    data['bone__'+b.name]=np.array([tuple(rig.matrix_world@b.head), tuple(rig.matrix_world@b.tail), tuple(rig.matrix_world.to_3x3()@b.x_axis), tuple(rig.matrix_world.to_3x3()@b.y_axis), tuple(rig.matrix_world.to_3x3()@b.z_axis)],dtype=np.float32)
np.savez(a[2], **data)
print('ok', len(data))
