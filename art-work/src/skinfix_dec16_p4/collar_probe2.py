import bpy, sys, bmesh, numpy as np
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=argv[0])
o=bpy.data.objects["Jules_Hoodie"]; me=o.data; X=np.array([o.matrix_world@v.co for v in me.vertices])
bm=bmesh.new(); bm.from_mesh(me)
bv=sorted(set(v.index for e in bm.edges if e.is_boundary for v in e.verts))
B=X[bv]; B=B[B[:,2]>1.3]
for z in np.arange(1.3,1.56,0.02):
    s=B[(B[:,2]>=z)&(B[:,2]<z+0.02)]
    if len(s): print("Z%.2f n%d x[%.3f,%.3f] y[%.3f,%.3f]"%(z,len(s),s[:,0].min(),s[:,0].max(),s[:,1].min(),s[:,1].max()))
