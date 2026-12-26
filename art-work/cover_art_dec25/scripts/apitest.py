import bpy
n=bpy.data.materials.new('m').node_tree.nodes.new('ShaderNodeBsdfHairPrincipled')
for p in ('MELANIN','COLOR','ABSORPTION'):
    n.parametrization=p
    print(p, [i.name for i in n.inputs if i.enabled])
