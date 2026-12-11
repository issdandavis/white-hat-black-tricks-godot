import bpy, sys
argv = sys.argv[sys.argv.index("--")+1:]
src, dst = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in bpy.data.objects:
    if o.type == "MESH":
        sk = len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0
        print("OBJ", o.name, len(o.data.vertices), "sk", sk, "vg", len(o.vertex_groups), "parent", o.parent.name if o.parent else None)
    elif o.type == "ARMATURE":
        print("ARM", o.name, len(o.data.bones))
print("ACTIONS", len(bpy.data.actions), [a.name for a in bpy.data.actions][:6])
if dst:
    bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS", export_morph=True, export_skins=True, export_image_format="AUTO")
    print("EXPORTED", dst)
