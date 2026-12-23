import bpy, json, mathutils, math
out=[]
for tag,path in [("UAL1","/workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL1_Standard.glb"),("UAL2","/workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL2_Standard.glb")]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    for act in bpy.data.actions:
        a.animation_data.action=act
        try:
            if a.animation_data.action_slot is None and len(act.slots): a.animation_data.action_slot=act.slots[0]
        except Exception as e: pass
        f0,f1=[int(round(x)) for x in act.frame_range]
        step=max(1,int(round((f1-f0)/40)))
        for fr in range(f0,f1+1,step):
            bpy.context.scene.frame_set(fr)
            bpy.context.view_layer.update()
            rec={"lib":tag,"action":act.name,"frame":fr,"joints":{}}
            for pb in a.pose.bones:
                rec["joints"][pb.name]=list(a.matrix_world @ pb.head)
                if pb.name.endswith("leaf_l") or pb.name.endswith("leaf_r") or "hand" in pb.name.lower():
                    rec["joints"][pb.name+"_tail"]=list(a.matrix_world @ pb.tail)
            out.append(rec)
json.dump(out,open("ual_joints.json","w"))
print("samples",len(out))
