"""Dump UV triangles + rest-pose world positions for Jules's clothing (read-only on the blend; nothing is saved).
blender -b characters/3d/jules_build_v3.blend --python src/char3d/s22_wear_dump.py
Writes src/char3d/_wear/<obj>.npz (uv[t,3,2], pos[t,3,3], nrm[t,3,3]); masks are rasterised by s23_wear_masks.py (plain Python)."""
import bpy, numpy as np, os
OUT = os.path.join(os.path.dirname(bpy.data.filepath), "../../src/char3d/_wear"); os.makedirs(OUT, exist_ok=True)
for name in ["Jules_Hoodie", "Jules_Jeans", "Jules_Shoes", "Jules_Cap"]:
    o = bpy.data.objects[name]; me = o.data; me.calc_loop_triangles()
    uvl = me.uv_layers.active.data; M = o.matrix_world; N = M.to_3x3()
    uv, pos, nrm = [], [], []
    for t in me.loop_triangles:
        uv.append([tuple(uvl[li].uv) for li in t.loops])
        pos.append([tuple(M @ me.vertices[v].co) for v in t.vertices])
        nrm.append([tuple((N @ me.vertices[v].normal).normalized()) for v in t.vertices])
    np.savez(os.path.join(OUT, name + ".npz"), uv=np.array(uv, np.float32), pos=np.array(pos, np.float32), nrm=np.array(nrm, np.float32))
    print("DUMP", name, len(uv))
