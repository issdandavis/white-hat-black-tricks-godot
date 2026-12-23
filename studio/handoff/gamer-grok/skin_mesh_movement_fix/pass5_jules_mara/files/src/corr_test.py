import bpy, sys, os, numpy as np
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
argv = sys.argv[sys.argv.index("--")+1:]
char = argv[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
TD = LocationService.get_mpfb_data("targets")
ORIG = {
 "jules": ({"gender": 1.0, "age": 0.43, "muscle": 0.62, "weight": 0.45, "proportions": 0.75, "height": 0.62}, {"african": 0.55, "caucasian": 0.30, "asian": 0.15},
   (("chin/chin-width-incr", 0.35), ("chin/chin-prominent-incr", 0.25), ("head/head-square", 0.35), ("mouth/mouth-lowerlip-volume-decr", 0.45),
    ("mouth/mouth-upperlip-volume-decr", 0.35), ("eyebrows/eyebrows-trans-down", 0.35), ("neck/neck-scale-horiz-incr", 0.35), ("nose/nose-width1-incr", 0.2))),
 "mara": ({"gender": 0.0, "age": 0.47, "muscle": 0.5, "weight": 0.5, "proportions": 0.72, "height": 0.45}, {"african": 0.20, "caucasian": 0.55, "asian": 0.25},
   (("chin/chin-prominent-incr", 0.15), ("head/head-oval", 0.30), ("mouth/mouth-lowerlip-volume-incr", 0.15),
    ("eyebrows/eyebrows-trans-up", 0.20), ("eyebrows/eyebrows-angle-up", 0.30), ("nose/nose-point-width-decr", 0.25), ("nose/nose-hump-incr", 0.15),
    ("cheek/l-cheek-bones-incr", 0.35), ("cheek/r-cheek-bones-incr", 0.35))),
}
mac, race, tg = ORIG[char]
macro = TargetService.get_default_macro_info_dict(); macro.update(mac); macro["race"] = race
h = HumanService.create_human(mask_helpers=False, macro_detail_dict=macro)
for t, w in tg:
    p = os.path.join(TD, t + ".target.gz")
    if os.path.exists(p): TargetService.load_target(h, p, weight=w)
    else: print("MISSING", t)
TargetService.bake_targets(h)
dg = bpy.context.evaluated_depsgraph_get()
A = np.array([h.matrix_world @ v.co for v in h.data.vertices])
print("MPFB verts", len(A), "matrix", h.matrix_world)
np.save("/tmp/p5/mpfb_orig_%s.npy" % char, A)
bpy.ops.import_scene.gltf(filepath=argv[1])
b = bpy.data.objects[char.capitalize() + "_Body"]
Bm = np.array([b.matrix_world @ v.co for v in b.data.vertices])
from mathutils.kdtree import KDTree
kd = KDTree(len(A))
for i, p in enumerate(A): kd.insert(p, i)
kd.balance()
d = []; idx = []
for p in Bm:
    co, i, dist = kd.find(p); d.append(dist); idx.append(i)
d = np.array(d)
print("glb body", len(Bm), "match dist: median %.5f p90 %.5f max %.5f  exact(<0.1mm) %d" % (np.median(d), np.percentile(d, 90), d.max(), (d < 1e-4).sum()))
hz = Bm[:, 2] > Bm[:, 2].max() - 0.3
print("head region: median %.5f max %.5f" % (np.median(d[hz]), d[hz].max()))
print("bb mpfb", A.min(0), A.max(0)); print("bb glb", Bm.min(0), Bm.max(0))
