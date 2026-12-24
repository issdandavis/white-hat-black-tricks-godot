import bpy, sys
bpy.ops.wm.open_mainfile(filepath='/workspace/jules-mara-hands-sculpt/v10/mara_v10hns.blend')
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, len(o.data.vertices) if o.type=='MESH' else '')
    if o.type=='MESH' and o.name.endswith('_Body'):
        sk = o.data.shape_keys
        print('KEYS', [ (k.name, round(k.value,3)) for k in sk.key_blocks] if sk else None)
        print('has_custom_normals', o.data.has_custom_normals)
        print('mods', [(m.type, getattr(m,'object',None)) for m in o.modifiers])
        print('vgroups', [g.name for g in o.vertex_groups][:80])
