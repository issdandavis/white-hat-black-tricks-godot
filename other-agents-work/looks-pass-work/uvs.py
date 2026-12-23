import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/college-hacker-game/art-work/characters/3d/jules.glb")
for o in bpy.data.objects:
    if o.type=="MESH": print("UV", o.name, [u.name for u in o.data.uv_layers], len(o.data.polygons))
