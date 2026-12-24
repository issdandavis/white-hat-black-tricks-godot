import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type in ('LIGHT','CAMERA') or o.name=='Icosphere':
        print(o.name, o.type, tuple(round(x,3) for x in o.matrix_world.translation), 'hide', o.hide_render, o.hide_viewport, 'dims', tuple(round(x,3) for x in o.dimensions), 'parent', o.parent.name if o.parent else None)
        if o.type=='LIGHT': print('   ', o.data.type, o.data.energy)
sc=bpy.context.scene
print('engine', sc.render.engine, 'world', sc.world.name if sc.world else None)
if sc.world and sc.world.use_nodes:
    for n in sc.world.node_tree.nodes: print('  wnode', n.type)
