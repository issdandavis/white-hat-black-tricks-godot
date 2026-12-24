"""Export sculpted blend to glb. Usage: blender -b <blend> -P export_glb.py -- <out.glb>"""
import bpy, sys, os
out = sys.argv[sys.argv.index('--')+1]
for o in bpy.data.objects:
    if o.animation_data: o.animation_data.action = None
    if o.type == 'ARMATURE':
        for pb in o.pose.bones: pb.matrix_basis.identity()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True, export_skins=True,
    export_all_influences=False, export_texcoords=True, export_normals=True, export_materials='EXPORT',
    export_morph=True, export_vertex_color='ACTIVE')
print('EXPORTED', out, os.path.getsize(out))
