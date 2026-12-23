import bpy, sys, numpy as np
glb = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
o = bpy.data.objects['Jules_Body']
print('mods', [(m.name, m.type) for m in o.modifiers], 'parent', o.parent, 'keys', [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else None)
co = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1,3)
print('raw', co.min(0), co.max(0))
dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
print('eval verts', len(me.vertices))
co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1,3)
print('eval', co.min(0), co.max(0))
rig = o.parent
print('rig action', rig.animation_data.action if rig.animation_data else None, 'frame', bpy.context.scene.frame_current)
