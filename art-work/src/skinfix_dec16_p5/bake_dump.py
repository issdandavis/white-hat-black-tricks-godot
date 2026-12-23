"""dump face-UV triangles + landmarks of a (pass 5 head) glb for the python texture painter"""
import bpy, sys, numpy as np
argv = sys.argv[sys.argv.index("--")+1:]
SRC, CH, OUT = argv
P = CH.capitalize()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
ob = {o.name: o for o in bpy.data.objects}
b = ob[P + "_Body"]; me = b.data; mw = np.array(b.matrix_world)
me.calc_loop_triangles()
n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1,3) @ mw[:3,:3].T + mw[:3,3]
nr = np.empty(n*3, np.float32); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1,3) @ mw[:3,:3].T
fmi = [i for i, m in enumerate(me.materials) if "Face" in m.name][0]
uvl = me.uv_layers.active.data
T = []; TU = []
for t in me.loop_triangles:
    if t.material_index != fmi: continue
    T.append(list(t.vertices)); TU.append([list(uvl[l].uv) for l in t.loops])
out = dict(co=co, nr=nr, T=np.array(T), TU=np.array(TU))
for s in ("L", "R"):
    e = ob[P + "_Eye_" + s]; X = np.array([e.matrix_world @ v.co for v in e.data.vertices]); out["eye_" + s] = X.mean(0); out["eyeR"] = np.linalg.norm(X - X.mean(0), axis=1).max()
for nm in ("HairBun", "Cap", "CapBrim", "Mouth", "Brow_L", "Brow_R"):
    o = ob.get(P + "_" + nm)
    if o is None: continue
    X = np.array([o.matrix_world @ v.co for v in o.data.vertices]); out[nm] = X
    if nm.startswith("Brow"):
        U = np.zeros((len(X), 2))
        for l in o.data.loops: U[l.vertex_index] = o.data.uv_layers.active.data[l.index].uv
        out[nm + "_uv"] = U
np.savez(OUT, **out); print("BAKEDUMP_OK", len(T))
