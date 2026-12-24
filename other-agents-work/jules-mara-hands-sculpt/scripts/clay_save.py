import bpy, sys
out=sys.argv[sys.argv.index('--')+1]
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':
                for l in list(n.outputs[0].links): m.node_tree.links.remove(l)
bpy.ops.wm.save_as_mainfile(filepath=out)
