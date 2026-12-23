import bpy, sys, numpy as np
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0]); CH=argv[1]; P=CH.capitalize()
O={o.name:o for o in bpy.data.objects}
def W(o):
    me=o.data;n=len(me.vertices);a=np.empty(n*3,np.float32)
    (me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices).foreach_get("co",a)
    a=a.reshape(n,3); m=np.array(O[o.name].matrix_world); return a@m[:3,:3].T+m[:3,3]
B=W(O[P+"_Body"]); 
for s in ("L","R"):
    E=W(O[P+"_Eye_"+s]); c=E.mean(0); print("EYE",s,c.round(4),"r",np.linalg.norm(E-c,axis=1).max().round(4))
M=W(O[P+"_Mouth"]); print("MOUTH min",M.min(0).round(4),"max",M.max(0).round(4))
# face material verts
me=O[P+"_Body"].data; fm=[i for i,m in enumerate(me.materials) if "Face" in m.name][0]
fv=np.unique([v for p in me.polygons if p.material_index==fm for v in p.vertices])
F=B[fv]; print("FACEMAT verts",len(fv),"min",F.min(0).round(4),"max",F.max(0).round(4))
mid=B[np.abs(B[:,0])<0.004]; mid=mid[mid[:,2]>1.3]
# profile: for z bins, min y (front-most) along midline
for z in np.arange(mid[:,2].min(),mid[:,2].max(),0.01):
    s=mid[(mid[:,2]>=z)&(mid[:,2]<z+0.01)]
    if len(s): print("PROF z%.3f fronty %.4f backy %.4f"%(z,s[:,1].min(),s[:,1].max()))
# head width per z
H=B[B[:,2]>1.3]
for z in np.arange(H[:,2].min(),H[:,2].max(),0.015):
    s=H[(H[:,2]>=z)&(H[:,2]<z+0.015)&(H[:,1]<-0.04)]
    if len(s): print("WID z%.3f halfwidth(front) %.4f n %d"%(z,np.abs(s[:,0]).max(),len(s)))
for nm in (P+"_Hair",P+"_HairCards",P+"_HairBun",P+"_Cap",P+"_Hoodie",P+"_HoodRoll",P+"_TeeCollar",P+"_Top"):
    if nm in O: X=W(O[nm]); print("BB",nm,X.min(0).round(4),X.max(0).round(4),len(X))
rig=[o for o in bpy.data.objects if o.type=="ARMATURE"][0]
for bn in ("neck","neck_01","head","eye_L","eye_R","jaw"):
    b=rig.data.bones.get(bn)
    if b: print("BONE",bn,(rig.matrix_world@b.head_local).to_tuple(4))
print("ALLBONES",[b.name for b in rig.data.bones])
