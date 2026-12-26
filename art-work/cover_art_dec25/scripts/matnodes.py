import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1]
bpy.ops.import_scene.gltf(filepath=a)
for mn in [m.name for m in bpy.data.materials if any(k in m.name for k in ('Face','Eye','Hair','Skin','Brow','Lash'))]:
    m=bpy.data.materials[mn]
    print('==',mn)
    for n in m.node_tree.nodes:
        extra=''
        if n.type=='NORMAL_MAP': extra=f' strength={n.inputs[0].default_value}'
        if n.type=='BSDF_PRINCIPLED': extra=' sss_method='+str(getattr(n,'subsurface_method',None))
        print('  ',n.type,n.name,extra)
    for l in m.node_tree.links:
        print('   L', l.from_node.name, l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
