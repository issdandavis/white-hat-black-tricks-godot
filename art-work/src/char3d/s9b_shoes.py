"""v2 step 3b: new shoes. A lofted plain skate-shoe upper (mid-height collar that tucks under the jean hem)
and a cupsole rebuilt from the upper's own outline. Re-runnable: it replaces the previous shoes and soles."""
import bpy, bmesh, numpy as np, math
rig = bpy.data.objects["Jules_Rig"]
# ---------------- shoes: lofted upper ----------------
old = bpy.data.objects["Jules_Shoes"]; shoe_mat = old.data.materials[0]
sole_mat = bpy.data.objects["Jules_Sole_L"].data.materials[0]
rings = {}
for nm in ("Jules_Sole_L", "Jules_Sole_R"):
    so = bpy.data.objects[nm]; SV = np.array([so.matrix_world @ v.co for v in so.data.vertices]); rings[nm] = SV[SV[:, 2] < 0.001][:, :2]
for nm in ("Jules_Shoes", "Jules_Sole_L", "Jules_Sole_R"):
    bpy.data.objects.remove(bpy.data.objects[nm])
outlines = {}
verts, faces, uvs_f, groups = [], [], [], []
NU, NV = 26, 22
for si, (side, nm) in enumerate(((1, "Jules_Sole_L"), (-1, "Jules_Sole_R"))):
    ring = rings[nm]
    y_heel, y_toe = ring[:, 1].max() - 0.004, ring[:, 1].min() + 0.004
    def xext(y):
        # width of the hull at y (from the polygon edges)
        xs = []; R = list(ring) + [ring[0]]
        order = np.argsort(np.arctan2(ring[:, 1] - ring[:, 1].mean(), ring[:, 0] - ring[:, 0].mean()))
        Rr = ring[order]; Rr = np.vstack([Rr, Rr[:1]])
        for a, b in zip(Rr[:-1], Rr[1:]):
            if (a[1] - y) * (b[1] - y) <= 0 and abs(b[1] - a[1]) > 1e-9:
                xs.append(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
        return (min(xs), max(xs)) if len(xs) >= 2 else (ring[:, 0].mean() - 0.03, ring[:, 0].mean() + 0.03)
    base = len(verts); z0 = 0.024; outline = []
    for iu in range(NU + 1):
        u = iu / NU; y = y_heel + (y_toe - y_heel) * u
        x0, x1 = xext(y); xc = (x0 + x1) / 2; a = (x1 - x0) / 2 - 0.003
        # height profile: collar 0.112 at the heel, dips to the throat, low rounded toe
        h = np.interp(u, [0.0, 0.12, 0.35, 0.55, 0.78, 0.92, 1.0], [0.112, 0.118, 0.105, 0.066, 0.044, 0.032, 0.014])
        end = min(1.0, math.sqrt(max(0.0, min(u, 1 - u)) / 0.06)) if (u < 0.06 or u > 0.94) else 1.0
        outline.append((y, xc - a * end, xc + a * end))
        for iv in range(NV):
            th = math.pi * iv / (NV - 1)
            cx = math.cos(th); sz = math.sin(th)
            px = xc + a * end * (np.sign(cx) * abs(cx) ** 0.7) * (0.93 if u < 0.25 else 1.0)
            pz = z0 + (h * end) * (sz ** 0.55)
            verts.append((px, y, pz)); uvs_f.append((0.5 * si + 0.5 * u, iv / (NV - 1)))
            groups.append(("foot_" + ("l" if side > 0 else "r"), "ball_" + ("l" if side > 0 else "r"), float(np.clip((u - 0.62) / 0.15, 0, 1))))
    for iu in range(NU):
        for iv in range(NV - 1):
            a0 = base + iu * NV + iv; faces.append((a0, a0 + 1, a0 + NV + 1, a0 + NV))
    # bottom (flat on the sole) and end caps
    for iu in range(NU):
        a0 = base + iu * NV; faces.append((a0 + NV - 1, a0, a0 + NV, a0 + 2 * NV - 1)[::-1])
    faces.append(tuple(base + iv for iv in range(NV))[::-1]); faces.append(tuple(base + NU * NV + iv for iv in range(NV)))
    outlines[side] = outline
me = bpy.data.meshes.new("Jules_Shoes"); me.from_pydata(verts, [], faces); me.update()
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
uvl = me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    for li in poly.loop_indices: uvl.data[li].uv = uvs_f[me.loops[li].vertex_index]
for p in me.polygons: p.use_smooth = True
o = bpy.data.objects.new("Jules_Shoes", me); bpy.context.scene.collection.objects.link(o); me.materials.append(shoe_mat)
for i, (g1, g2, w) in enumerate(groups):
    for g, ww in ((g1, 1 - w), (g2, w)):
        if ww <= 0: continue
        vg = o.vertex_groups.get(g) or o.vertex_groups.new(name=g); vg.add([i], ww, "REPLACE")
sub = o.modifiers.new("Subsurf", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
am = o.modifiers.new("Armature", "ARMATURE"); am.object = rig; o.parent = rig
# cupsole from the upper's outline (+4 mm all round), 2.4 cm tall, toe and heel rounded by the bevel
for side in (1, -1):
    ol = outlines[side]
    left = [(x0 - 0.004, y) for (y, x0, x1) in ol]; right = [(x1 + 0.004, y) for (y, x0, x1) in ol]
    poly = right + left[::-1]
    # push the heel and toe ends out a little so the sole wraps them
    yh, yt = ol[0][0], ol[-1][0]
    poly = [(x, y + 0.005 if abs(y - yh) < 1e-6 else (y - 0.006 if abs(y - yt) < 1e-6 else y)) for x, y in poly]
    sm = bpy.data.meshes.new("sole"); bm = bmesh.new()
    bot = [bm.verts.new((x, y, 0.0)) for x, y in poly]; top = [bm.verts.new((x, y, 0.026)) for x, y in poly]
    bm.faces.new(bot[::-1]); bm.faces.new(top); n = len(poly)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(sm); bm.free()
    so = bpy.data.objects.new("Jules_Sole_" + ("L" if side > 0 else "R"), sm); bpy.context.scene.collection.objects.link(so); sm.materials.append(sole_mat)
    bv = so.modifiers.new("bev", "BEVEL"); bv.width = 0.005; bv.segments = 3; bv.limit_method = "ANGLE"
    bone = "foot_" + ("l" if side > 0 else "r"); vg = so.vertex_groups.new(name=bone); vg.add(list(range(len(sm.vertices))), 1.0, "REPLACE")
    am = so.modifiers.new("Armature", "ARMATURE"); am.object = rig; so.parent = rig
print("SHOES lofted", len(verts), "verts")
bpy.ops.wm.save_mainfile()
