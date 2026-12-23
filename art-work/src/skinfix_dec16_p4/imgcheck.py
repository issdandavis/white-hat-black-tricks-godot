import bpy, sys, numpy as np
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=argv[0])
for im in bpy.data.images:
    if "face_albedo" in im.name or "brow_rgba" in im.name:
        px=np.array(im.pixels[:]).reshape(-1,4); print("IMG",im.name,im.size[:],"rgbstd %.4f amean %.4f"%(px[:,:3].std(),px[:,3].mean()))
