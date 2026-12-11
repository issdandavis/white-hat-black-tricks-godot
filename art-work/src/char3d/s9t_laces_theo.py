"""Theo: gold laces on the coral sneakers (his accent, with the wrist cord). Flat lace rungs laid on the shoe top by ray casting down,
plus a small bow and two tails at the throat. Re-runnable (replaces Theo_Laces_*). usage: blender -b theo_build.blend --python s9t_laces_theo.py"""
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mats
rig = bpy.data.objects["Theo_Rig"]; sh = bpy.data.objects["Theo_Shoes"]
for o in list(bpy.data.objects):
    if o.name.startswith("Theo_Laces"): bpy.data.objects.remove(o)
V = np.array([sh.matrix_world @ v.co for v in sh.data.vertices])
tris = []
for p in sh.data.polygons:
    vs = list(p.vertices)
    for i in range(1, len(vs) - 1): tris.append((vs[0], vs[i], vs[i + 1]))
bvh = BVHTree.FromPolygons([Vector(x) for x in V], tris)
mat = mats.simple("Theo_Laces", "#D9A62A", 0.6, bump_scale=3500, bump_str=0.25)
def top_z(x, y):
    hit = bvh.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1)))
    return hit[0].z if hit[0] is not None else None
made = []
for side, bone in ((1, "foot_l"), (-1, "foot_r")):
    S = V[V[:, 0] * side > 0.0]
    yh, yt = S[:, 1].max(), S[:, 1].min(); L = yh - yt
    objs = []
    rungs = []
    for u in (0.405, 0.475, 0.545, 0.615):
        y = yh - u * L
        row = S[np.abs(S[:, 1] - y) < 0.006]
        x0, x1 = row[:, 0].min(), row[:, 0].max()
        xc = (x0 + x1) / 2; a = (x1 - x0) / 2
        pts = []
        for k in range(11):
            x = xc + a * (-0.62 + 1.24 * k / 10)
            z = top_z(x, y)
            if z is not None: pts.append((x, y, z + 0.0016))
        rungs.append(pts)
    bm = bmesh.new()
    for pts in rungs:
        w = 0.0032
        prev = None
        for (x, y, z) in pts:
            a_ = bm.verts.new((x, y - w, z)); b_ = bm.verts.new((x, y + w, z))
            if prev: bm.faces.new((prev[0], prev[1], b_, a_))
            prev = (a_, b_)
    # criss-cross: diagonal links between neighbouring rung ends
    for r0, r1 in zip(rungs[:-1], rungs[1:]):
        for (pa, pb) in ((r0[1], r1[-2]), (r0[-2], r1[1])):
            pa = Vector(pa); pb = Vector(pb); n = 6
            prev = None
            for k in range(n + 1):
                q = pa.lerp(pb, k / n); z = top_z(q.x, q.y)
                q.z = (z if z is not None else q.z) + 0.0028
                d = (pb - pa).normalized(); perp = Vector((-d.y, d.x, 0)) * 0.0024
                a_ = bm.verts.new(q - perp); b_ = bm.verts.new(q + perp)
                if prev: bm.faces.new((prev[0], prev[1], b_, a_))
                prev = (a_, b_)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Theo_Laces_%s" % ("L" if side > 0 else "R")); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    sol = o.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.0016; sol.offset = 1
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    am = o.modifiers.new("Armature", "ARMATURE"); am.object = rig; o.parent = rig
    made.append(o)
    # bow at the throat: two loops and two tails, built from the first rung's centre
    pts = rungs[0]; cx, cy_, cz = pts[len(pts) // 2]
    parts = []
    for sgn in (1, -1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0105, minor_radius=0.0028, major_segments=16, minor_segments=6,
                                         location=(cx + sgn * 0.011, cy_ - 0.002, cz + 0.004), rotation=(math.radians(78), 0, math.radians(sgn * 18)))
        t = bpy.context.active_object; t.scale = (1.0, 1.0, 0.7); bpy.ops.object.transform_apply(scale=True); parts.append(t)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + sgn * 0.009, cy_ - 0.016, cz + 0.0035), rotation=(math.radians(8), 0, math.radians(sgn * 22)))
        tl = bpy.context.active_object; tl.scale = (0.0045, 0.030, 0.0022); bpy.ops.object.transform_apply(scale=True); parts.append(tl)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.0042, location=(cx, cy_ - 0.001, cz + 0.004)); parts.append(bpy.context.active_object)
    for p in parts:
        p.name = "Theo_Laces_Bow_%s" % ("L" if side > 0 else "R")
        p.data.materials.clear(); p.data.materials.append(mat)
        vg = p.vertex_groups.new(name=bone); vg.add(list(range(len(p.data.vertices))), 1.0, "REPLACE")
        am = p.modifiers.new("Armature", "ARMATURE"); am.object = rig; p.parent = rig
        for q_ in p.data.polygons: q_.use_smooth = True
    print("LACES", side, "rungs", len(rungs), "bow parts", len(parts))
bpy.ops.wm.save_mainfile()
