"""Pass 5: build MakeHuman/MPFB (CC0 hm08) heads for Jules and Mara from authored anatomical targets and
optionally render clay previews. Usage: blender -b --python gen_heads.py -- variants.json outdir [render]"""
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
argv = sys.argv[sys.argv.index("--")+1:]
spec = json.load(open(argv[0])); OUT = argv[1]; RENDER = len(argv) > 2 and argv[2] == "render"
os.makedirs(OUT, exist_ok=True)
TD = LocationService.get_mpfb_data("targets")
def build(v):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    macro = TargetService.get_default_macro_info_dict(); macro.update(v["macro"]); macro["race"] = v["race"]
    h = HumanService.create_human(mask_helpers=False, macro_detail_dict=macro)
    for t, w in v["targets"]:
        if w == 0: continue
        p = os.path.join(TD, t + ".target.gz")
        if os.path.exists(p): TargetService.load_target(h, p, weight=w)
        else: print("MISSING_TARGET", t)
    TargetService.bake_targets(h)
    return h
def clay_render(h, path):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.device = "CPU"
    sc.render.resolution_x = 360; sc.render.resolution_y = 420
    m = bpy.data.materials.new("clay"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.62, 0.42, 0.33, 1)
    b.inputs["Roughness"].default_value = 0.5
    h.data.materials.clear(); h.data.materials.append(m)
    for p in h.data.polygons: p.use_smooth = True
    # hide helper geometry (MakeHuman helpers are in vertex groups starting with "helper")
    hg = [g.index for g in h.vertex_groups if g.name.startswith("helper") or g.name.startswith("joint")]
    co = np.array([v.co[:] for v in h.data.vertices])
    import bmesh
    bm = bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table()
    dl = bm.verts.layers.deform.active
    kill = [v for v in bm.verts if dl and any(k in hg for k in v[dl].keys())]
    bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(h.data); bm.free()
    co = np.array([h.matrix_world @ v.co for v in h.data.vertices])
    top = co[:, 2].max(); eyez = top - 0.12
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.035, 1)
    L = bpy.data.lights.new("k", "AREA"); L.energy = 40; L.size = 0.5
    lo = bpy.data.objects.new("k", L); sc.collection.objects.link(lo); lo.location = (-0.6, -1.0, top + 0.4); lo.rotation_euler = (math.radians(55), 0, math.radians(-30))
    L2 = bpy.data.lights.new("f", "AREA"); L2.energy = 8; L2.size = 1
    lo2 = bpy.data.objects.new("f", L2); sc.collection.objects.link(lo2); lo2.location = (0.8, -0.8, top); lo2.rotation_euler = (math.radians(70), 0, math.radians(45))
    cam = bpy.data.cameras.new("c"); cam.lens = 110
    co_ = bpy.data.objects.new("c", cam); sc.collection.objects.link(co_); sc.camera = co_
    for tag, ang in (("front", 0), ("q34", 35)):
        a = math.radians(ang); r = 0.95
        co_.location = (math.sin(a) * r * -1 * -1, -math.cos(a) * r, eyez)
        d = Vector((0, -0.02, eyez - 0.01)) - co_.location
        co_.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = path + "_" + tag + ".png"; bpy.ops.render.render(write_still=True)
for v in spec:
    h = build(v)
    co = np.array([h.matrix_world @ x.co for x in h.data.vertices], np.float32)
    np.save(os.path.join(OUT, v["name"] + ".npy"), co)
    print("BUILT", v["name"], len(co))
    if RENDER: clay_render(h, os.path.join(OUT, v["name"]))
