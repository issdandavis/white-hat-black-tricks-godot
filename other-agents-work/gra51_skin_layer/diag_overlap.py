import bpy, numpy as np, sys
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--') + 1:]
who, act, frame = args[0], args[1], float(args[2])
W = who.capitalize()
cloths = {'jules': ['Jules_Hoodie', 'Jules_Jeans', 'Jules_Strap_L', 'Jules_Strap_R'], 'mara': ['Mara_Top', 'Mara_Pants', 'Mara_Apron']}[who]
D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
V = D[f'{W}_Body|{act}'][fi].astype(np.float64); TB = D[f'{W}_Body|tris']
bb = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in TB], all_triangles=True)
def mk(name, V, T, base, mark_tris=()):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(t) for t in T]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    cols = np.tile(np.array(base, dtype=np.float32), (len(V), 1))
    for t in mark_tris: cols[T[t]] = (1, 0, 0, 1)
    at.data.foreach_set('color', cols.ravel())
bpy.ops.wm.read_factory_settings(use_empty=True)
mk('body', V, TB, (0.85, 0.62, 0.5, 1))
allpts = []
for c in cloths:
    C = D[f'{c}|{act}'][fi].astype(np.float64); TC = D[f'{c}|tris']
    cb = BVHTree.FromPolygons([tuple(v) for v in C], [tuple(t) for t in TC], all_triangles=True)
    ov = bb.overlap(cb)
    ct = sorted(set(b for a, b in ov))
    mk(c, C, TC, (0.3, 0.4, 0.8, 1), ct)
    if ct:
        pts = C[TC[ct]].reshape(-1, 3); allpts.append(pts)
        print(c, 'intersecting cloth tris', len(ct), 'bbox', pts.min(0).round(3), pts.max(0).round(3))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'VERTEX'
sc.render.resolution_x = 600; sc.render.resolution_y = 800
cam_d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.type = 'ORTHO'; cam_d.ortho_scale = 1.9
ctr = (V.min(0) + V.max(0)) / 2
views = [((0, -4, 0), (1.5708, 0, 0)), ((0, 4, 0), (1.5708, 0, 3.1416))]
if allpts:
    P = np.vstack(allpts); pc = (P.min(0) + P.max(0)) / 2
    views.append(((0, -4, 0), (1.5708, 0, 0)))
for i, (off, rot) in enumerate(views):
    if i < 2:
        cam.location = ctr + np.array(off); cam_d.ortho_scale = 1.9
    else:
        cam.location = pc + np.array(off); cam_d.ortho_scale = max(0.35, float((P.max(0) - P.min(0)).max()) * 1.6)
    cam.rotation_euler = rot
    sc.render.filepath = f'/workspace/gra51_skin_layer/renders/ovl_{who}_{act}_{int(frame)}_{i}.png'
    bpy.ops.render.render(write_still=True)
