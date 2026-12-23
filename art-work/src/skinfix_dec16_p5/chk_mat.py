import bpy, sys, numpy as np
argv = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
P = argv[1].capitalize(); b = bpy.data.objects[P + "_Body"]; me = b.data
co = np.array([b.matrix_world @ v.co for v in me.vertices])
HV = np.load("/tmp/p5/hairv_%s.npz" % argv[1]); BD = np.load("/tmp/p5/bd_%s.npz" % argv[1])
from mathutils.kdtree import KDTree
kd = KDTree(len(BD["co"]))
for i, p in enumerate(BD["co"]): kd.insert(p, i)
kd.balance()
dens = np.array([HV["dens"][kd.find(p)[1]] for p in co])
fmi = [i for i, m in enumerate(me.materials) if "Face" in m.name][0]
print("MATS", [m.name for m in me.materials])
vm = np.zeros(len(co), int)
for p in me.polygons:
    for v in p.vertices: vm[v] = max(vm[v], 1 if p.material_index == fmi else 0) if vm[v] != 2 else 2
nf = np.zeros(len(co), bool)
for p in me.polygons:
    if p.material_index != fmi:
        for v in p.vertices: nf[v] = True
h = dens > 0.3
print("hair verts", h.sum(), "of which touch non-face faces", (h & nf).sum())
ez = float(HV["ez"]); hc = HV["hc"]
X = co[h & nf]; th = np.degrees(np.arctan2(X[:,0], -(X[:,1]-hc[1])))
print("nonface hair verts theta range", np.percentile(np.abs(th),[0,25,50,75,100]).round(0), "z-ez", np.percentile(X[:,2]-ez,[0,50,100]).round(3))
