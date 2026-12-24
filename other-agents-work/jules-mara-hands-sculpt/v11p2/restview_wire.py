import bpy
exec(open('/workspace/jules-mara-hands-sculpt/v11p2/clay.py').read())
exec(open('/workspace/jules-mara-hands-sculpt/v11p2/restview_tip_nn.py').read())

body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
m=bpy.data.materials.new('wire'); m.use_nodes=True
b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.02,0.02,0.02,1)
body.modifiers.new('wf','WIREFRAME')
body.modifiers['wf'].thickness=0.00012
body.modifiers['wf'].use_replace=False
body.data.materials.append(m)
body.modifiers['wf'].material_offset=len(body.data.materials)-1
for nm in ['tippalm2','palm']:
    pass
