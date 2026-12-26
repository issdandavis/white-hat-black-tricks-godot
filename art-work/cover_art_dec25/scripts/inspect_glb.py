import bpy, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
path = sys.argv[sys.argv.index('--')+1]
bpy.ops.import_scene.gltf(filepath=path)
for o in bpy.data.objects:
    if o.type=='MESH':
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
        mn=[round(min(v[i] for v in bb),3) for i in range(3)]; mx=[round(max(v[i] for v in bb),3) for i in range(3)]
        mats=[m.name if m else None for m in o.data.materials]
        sk = [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
        print(f"MESH {o.name} parent={o.parent.name if o.parent else None} v={len(o.data.vertices)} f={len(o.data.polygons)} mn={mn} mx={mx} mats={mats} uv={[u.name for u in o.data.uv_layers]} sk={sk[:40]} hide={o.hide_render}")
    elif o.type=='ARMATURE':
        print(f"ARM {o.name} bones={len(o.data.bones)}", [b.name for b in o.data.bones])
    else:
        print(o.type, o.name)
for a in bpy.data.actions:
    print("ACTION", a.name, tuple(round(x,1) for x in a.frame_range))
for m in bpy.data.materials:
    if not m.use_nodes: continue
    bsdf=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
    imgs=[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
    info=''
    if bsdf:
        b=bsdf[0]
        info=' '.join(f"{k}={tuple(round(x,3) for x in b.inputs[k].default_value) if hasattr(b.inputs[k].default_value,'__len__') else round(b.inputs[k].default_value,3)}{'(linked)' if b.inputs[k].is_linked else ''}" for k in ['Base Color','Roughness','Metallic','Alpha','Subsurface Weight'] if k in b.inputs)
    print("MAT", m.name, m.blend_method if hasattr(m,'blend_method') else '', info, imgs)
