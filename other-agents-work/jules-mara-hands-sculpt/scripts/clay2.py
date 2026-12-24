import bpy, sys
out=sys.argv[sys.argv.index('--')+1]
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':
                for inp in ('Normal','Base Color'):
                    for l in list(n.inputs[inp].links): m.node_tree.links.remove(l)
                n.inputs['Base Color'].default_value=(0.8,0.8,0.8,1)
bpy.ops.wm.save_as_mainfile(filepath=out)
