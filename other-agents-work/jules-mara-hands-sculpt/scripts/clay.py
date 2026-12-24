import bpy
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':
                for l in list(n.outputs[0].links): m.node_tree.links.remove(l)
