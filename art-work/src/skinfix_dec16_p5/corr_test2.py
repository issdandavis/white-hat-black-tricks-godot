import bpy, sys, numpy as np
argv = sys.argv[sys.argv.index("--")+1:]
char = argv[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
A = np.load("/tmp/p5/mpfb_orig_%s.npy" % char)
bpy.ops.import_scene.gltf(filepath=argv[1])
b = bpy.data.objects[char.capitalize() + "_Body"]
Bm = np.array([b.matrix_world @ v.co for v in b.data.vertices])
from scipy.spatial import cKDTree
