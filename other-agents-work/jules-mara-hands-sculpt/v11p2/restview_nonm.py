import bpy, sys
src=open('restview.py').read()
mode=sys.argv[-1]
body_hook='''
for o in bpy.data.objects:
    if o.type=='MESH':
        for s in o.material_slots:
            m=s.material
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type=='BSDF_PRINCIPLED':
                        for inp in MODE:
                            for l in list(n.inputs[inp].links): m.node_tree.links.remove(l)
                        if inp=='Base Color': n.inputs['Base Color'].default_value=(0.8,0.6,0.5,1)
'''
M={'nonm':"('Normal',)", 'noalb':"('Base Color',)", 'clay':"('Base Color','Normal')"}[mode]
src=src.replace("arm = [o", body_hook.replace('MODE',M)+"\narm = [o",1)
exec(src)
