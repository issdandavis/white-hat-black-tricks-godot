# Shoe fix: toes showed through the shoe shell ("toe shoes") and a hole by the sole showed skin.
# Merge the toes into a toe box, fill the low holes, and drop the hidden body feet.
import bpy, bmesh, numpy as np
from mathutils import Vector
o = bpy.data.objects["Jules_Shoes"]; mw = o.matrix_world; mwi = mw.inverted()
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
edges = [e for e in bm.edges if e.is_boundary and (mw @ e.verts[0].co).z < 0.08]
res = bmesh.ops.holes_fill(bm, edges=edges, sides=0); print("FIX shoe holes", len(res["faces"]))
toe = [v for v in bm.verts if (mw @ v.co).y < -0.13]
for it in range(40):
    new = {}
    for v in toe:
        nb = [e.other_vert(v).co for e in v.link_edges]
        if nb:
            avg = sum(nb, Vector()) / len(nb)
            new[v] = v.co.lerp(avg, 0.6)
    for v, c in new.items():
        z = v.co.z
        v.co = c
        v.co.z = max(min(z, c.z), 0.0) if (mw @ v.co).z < 0.02 else c.z   # keep the sole flat
bm.normal_update()
for v in toe:
    v.co += v.normal * 0.004
bm.to_mesh(o.data); bm.free(); o.data.update()
print("FIX toe verts smoothed", len(toe))
b = bpy.data.objects["Jules_Body"]; bm = bmesh.new(); bm.from_mesh(b.data)
dead = [v for v in bm.verts if (b.matrix_world @ v.co).z < 0.115 and abs((b.matrix_world @ v.co).x) < 0.3]
bmesh.ops.delete(bm, geom=dead, context="VERTS"); bm.to_mesh(b.data); bm.free(); b.data.update()
print("FIX body foot verts removed", len(dead))
bpy.ops.wm.save_mainfile()
