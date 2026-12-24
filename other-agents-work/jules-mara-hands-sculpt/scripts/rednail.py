import bpy, sys
out=sys.argv[sys.argv.index('--')+1]
for o in bpy.data.objects:
    if 'nail' in o.name.lower():
        m=bpy.data.materials.new('red_'+o.name); m.use_nodes=True
        b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
        b.inputs['Base Color'].default_value=(1,0,0,1)
        o.data.materials.clear(); o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=out)
