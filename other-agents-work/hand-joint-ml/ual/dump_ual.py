import bpy, json, sys
out={}
for tag,path in [("UAL1","/workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL1_Standard.glb"),("UAL2","/workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL2_Standard.glb")]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    bones=[b.name for b in a.data.bones]
    fingers=[b for b in bones if any(k in b.lower() for k in ["index","middle","ring","pinky","thumb"])]
    rest={b.name:{"head":list(b.head_local),"tail":list(b.tail_local),"parent":b.parent.name if b.parent else None} for b in a.data.bones}
    acts={}
    for act in bpy.data.actions:
        fr=act.frame_range
        acts[act.name]=[float(fr[0]),float(fr[1])]
    out[tag]={"bones":bones,"fingers":fingers,"rest":rest,"actions":acts}
    print(tag,len(bones),"fingers",len(fingers),fingers[:8],"actions",len(acts))
json.dump(out,open("ual_info.json","w"),indent=1)
