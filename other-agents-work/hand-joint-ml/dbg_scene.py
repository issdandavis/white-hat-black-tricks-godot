import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_mesh_upgrade/jules.glb')
for o in bpy.data.objects:
    print(o.name, o.type, tuple(round(v,2) for v in o.location), 'hide_render', o.hide_render, 'dims', tuple(round(v,2) for v in o.dimensions) if o.type=='MESH' else '')
