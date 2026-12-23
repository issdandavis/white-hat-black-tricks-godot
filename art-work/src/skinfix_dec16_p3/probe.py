import bpy, sys, numpy as np
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
ch=argv[1]; P=ch.capitalize()
rig=[o for o in bpy.data.objects if o.type=="ARMATURE"][0]
def W(o):
    me=o.data; X=np.array([o.matrix_world @ v.co for v in me.vertices]); return X
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type!="MESH": continue
    if not any(k in o.name for k in ["Eye_L","Mouth","HairBun","CapButton","Cap","Body","Hoodie","HoodRoll","Hair","Top","TeeCollar","Vest","Apron"]): continue
    X=W(o); print("OBJ",o.name,"verts",len(X),"min",X.min(0).round(3),"max",X.max(0).round(3),"parent",o.parent.name if o.parent else None,o.parent_type,o.parent_bone,"groups",[g.name for g in o.vertex_groups][:4], len(o.vertex_groups), "mods",[m.type for m in o.modifiers])
    if "Eye_L" in o.name:
        me=o.data; uv=me.uv_layers.active.data
        c=X.mean(0); 
        # forward = -Y in blender (gltf +Z -> blender -Y)
        for li,l in enumerate(me.loops):
            pass
        vi_f=int(np.argmin(X[:,1])); vi_b=int(np.argmax(X[:,1]))
        uvs={}
        for l in me.loops: uvs.setdefault(l.vertex_index,[]).append(tuple(round(x,3) for x in uv[l.index].uv))
        print(" eye center",c.round(4),"front v",X[vi_f].round(4),uvs[vi_f][:3],"back",uvs[vi_b][:2])
        d=X-c; r=np.linalg.norm(d,axis=1); print(" radius",r.min().round(4),r.max().round(4))
        # uv v vs angle from front
        ang=np.degrees(np.arccos(np.clip(-d[:,1]/r,-1,1)))
        for a0 in [0,10,20,30,45,60,90,135]:
            idx=np.where(np.abs(ang-a0)<3)[0][:2]
            print("  ang",a0,[uvs[i][0] for i in idx])
    if o.name.endswith("_Body"):
        me=o.data; print(" mats",[m.name for m in me.materials], "colattrs",[a.name for a in me.color_attributes], "shapekeys", len(me.shape_keys.key_blocks) if me.shape_keys else 0)
b=rig.data.bones["head"]; print("HEAD bone", (rig.matrix_world @ b.head_local).to_tuple(3), (rig.matrix_world @ b.tail_local).to_tuple(3))
print("bones", [bb.name for bb in rig.data.bones if any(k in bb.name for k in ["head","neck","eye","jaw"])])
