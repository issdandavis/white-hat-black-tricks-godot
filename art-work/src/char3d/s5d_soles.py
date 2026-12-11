import bpy, bmesh, numpy as np
import bpy, bmesh, numpy as np
sh = bpy.data.objects["Jules_Shoes"]; rig = bpy.data.objects["Jules_Rig"]; mw = sh.matrix_world
co = np.array([mw @ v.co for v in sh.data.vertices])
mat = bpy.data.materials.new("Jules_Sole"); mat.use_nodes = True
P = mat.node_tree.nodes["Principled BSDF"]; P.inputs["Base Color"].default_value = (0.80, 0.78, 0.73, 1); P.inputs["Roughness"].default_value = 0.6
for side, bone in ((1, "foot_l"), (-1, "foot_r")):
    c = co[(co[:, 0] * side > 0) & (co[:, 2] < 0.04)]
    # footprint = 2D convex hull of the shoe's low vertices, pushed out 3 mm
    pts = sorted(set((round(float(x), 4), round(float(y), 4)) for x, y in c[:, :2]))
    def cross(o_, a, b): return (a[0]-o_[0])*(b[1]-o_[1]) - (a[1]-o_[1])*(b[0]-o_[0])
    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0: lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0: upper.pop()
        upper.append(q)
    hull = np.array(lower[:-1] + upper[:-1]); cen = hull.mean(0)
    d = hull - cen; hull = cen + d * (1 + 0.004 / np.linalg.norm(d, axis=1, keepdims=True))
    me = bpy.data.meshes.new("sole"); bm = bmesh.new()
    bot = [bm.verts.new((x, y, 0.0)) for x, y in hull]; top = [bm.verts.new((x, y, 0.024)) for x, y in hull]
    bm.faces.new(bot[::-1]); bm.faces.new(top)
    n = len(hull)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("Jules_Sole_" + ("L" if side > 0 else "R"), me); bpy.context.scene.collection.objects.link(o)
    sx, sy = np.ptp(hull[:, 0]), np.ptp(hull[:, 1])
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.006; bv.segments = 3; bv.limit_method = "ANGLE"
    me.materials.append(mat)
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    am = o.modifiers.new("Armature", "ARMATURE"); am.object = rig
    o.parent = rig
    print("FIX sole", o.name, round(sx, 3), round(sy, 3))
# shoe upper: no white rule any more (the slab is the sole)
for n in bpy.data.materials["Jules_Shoes"].node_tree.nodes:
    if n.type == "MATH" and n.operation == "LESS_THAN":
        n.inputs[1].default_value = -1.0
bpy.ops.wm.save_mainfile()
