# Shoe fix 2: close the ankle gap (extend the shoe collar up under the jeans) and smooth the toe box more.
import bpy, bmesh
from mathutils import Vector
o = bpy.data.objects["Jules_Shoes"]; mw = o.matrix_world
bm = bmesh.new(); bm.from_mesh(o.data)
top = [e for e in bm.edges if e.is_boundary and (mw @ e.verts[0].co).z > 0.09]
ext = bmesh.ops.extrude_edge_only(bm, edges=top)
nv = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
for v in nv:
    v.co.z += 0.06
print("FIX collar verts", len(nv))
toe = [v for v in bm.verts if (mw @ v.co).y < -0.12 and v not in nv]
for it in range(120):
    new = {}
    for v in toe:
        nb = [e.other_vert(v).co for e in v.link_edges]
        avg = sum(nb, Vector()) / len(nb)
        c = v.co.lerp(avg, 0.5)
        if v.co.z < 0.015: c.z = v.co.z
        new[v] = c
    for v, c in new.items(): v.co = c
bm.normal_update()
for v in toe: v.co += v.normal * 0.002
bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_mainfile()
