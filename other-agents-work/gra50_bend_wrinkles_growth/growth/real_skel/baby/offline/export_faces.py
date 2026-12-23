import bpy, numpy as np, os
bpy.ops.wm.open_mainfile(filepath='/workspace/gra50_bend_wrinkles_growth/growth/real_skel/bp3d_skeleton.blend')
out = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    o.data.calc_loop_triangles()
    out[o.name.split('|', 1)[0]] = np.array([t.vertices[:] for t in o.data.loop_triangles], dtype=np.int32).reshape(-1, 3)
np.savez_compressed('/workspace/gra50_bend_wrinkles_growth/growth/real_skel/baby/offline/bp3d_faces.npz', **out)
print('exported', len(out))
