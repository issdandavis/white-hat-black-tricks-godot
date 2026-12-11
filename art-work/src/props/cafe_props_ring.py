import bmesh
import plib
from plib import *
def ring_slab(name, outer, inner, z0, z1, m, c=(0, 0, 0), bevel=0.0):
    bm = bmesh.new(); n = len(outer)
    ob_ = [bm.verts.new((p[0] * MM, p[1] * MM, z0 * MM)) for p in outer]; ot = [bm.verts.new((p[0] * MM, p[1] * MM, z1 * MM)) for p in outer]
    ib = [bm.verts.new((p[0] * MM, p[1] * MM, z0 * MM)) for p in inner]; it = [bm.verts.new((p[0] * MM, p[1] * MM, z1 * MM)) for p in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob_[i], ob_[j], ot[j], ot[i]))        # outer wall
        bm.faces.new((ib[j], ib[i], it[i], it[j]))          # inner wall
        bm.faces.new((ot[i], ot[j], it[j], it[i]))          # top
        bm.faces.new((ob_[j], ob_[i], ib[i], ib[j]))        # bottom
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = plib._obj(name, bm, m); ob.location = Vector(c) * MM
    if bevel: bevel_apply(ob, bevel)
    return plib._finish(ob)

