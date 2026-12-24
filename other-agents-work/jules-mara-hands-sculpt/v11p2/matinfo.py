import bpy
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
for s in body.material_slots:
    m=s.material
    print('MAT', m.name)
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type in ('TEX_IMAGE','VERTEX_COLOR','ATTRIBUTE','NORMAL_MAP','BUMP','BSDF_PRINCIPLED','MIX','MIX_RGB'):
                extra=''
                if n.type=='TEX_IMAGE' and n.image: extra=n.image.name+' '+str(tuple(n.image.size))
                if n.type in ('ATTRIBUTE','VERTEX_COLOR'): extra=getattr(n,'attribute_name',getattr(n,'layer_name',''))
                print('   ',n.type, n.name, extra)
        for l in m.node_tree.links:
            if l.to_node.type=='BSDF_PRINCIPLED' or l.to_node.type=='NORMAL_MAP':
                print('    link', l.from_node.name, l.from_socket.name,'->',l.to_node.name, l.to_socket.name)
print('color attrs', [(a.name,a.domain,a.data_type) for a in body.data.color_attributes], 'uv', [u.name for u in body.data.uv_layers])
