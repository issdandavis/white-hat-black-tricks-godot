import bpy, sys, numpy as np
a=sys.argv[sys.argv.index('--')+1:]
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=p)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    clips={}
    for t in arm.animation_data.nla_tracks:
        for s in t.strips: clips[t.name]=s.action
    data={}
    for name,act in clips.items():
        arm.animation_data.action=act
        if len(act.slots): arm.animation_data.action_slot=act.slots[0]
        f0,f1=act.frame_range
        fr=[]
        for f in np.linspace(f0,f1,9):
            bpy.context.scene.frame_set(int(f), subframe=float(f-int(f)))
            dg=bpy.context.evaluated_depsgraph_get(); ae=arm.evaluated_get(dg)
            fr.append({pb.name: np.array(ae.matrix_world @ pb.matrix) for pb in ae.pose.bones})
        data[name]=fr
    return data
A=load(a[0]); B=load(a[1])
for c in A:
    worst={}
    for fa,fb in zip(A[c],B[c]):
        for b in fa:
            d=np.abs(fa[b]-fb[b]).max()
            worst[b]=max(worst.get(b,0),d)
    big={b:round(float(v)*1000,2) for b,v in worst.items() if v>0.002}
    print('CMP', c, 'maxdiff_mm', round(max(worst.values())*1000,2), big)
