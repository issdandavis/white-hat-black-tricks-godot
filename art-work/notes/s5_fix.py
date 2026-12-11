# Fix pass on jules_build.blend after the first final renders:
# 1) delete leftover body faces under the jeans (knee skin poked through)
# 2) trim the tee collar side ends (white specks at the neck sides)
import bpy, bmesh, numpy as np
def kill(obj, pred):
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me)
    mw = obj.matrix_world
    dead = [v for v in bm.verts if pred(mw @ v.co)]
    bmesh.ops.delete(bm, geom=dead, context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
    print("FIX", obj.name, "removed", len(dead))
kill(bpy.data.objects["Jules_Body"], lambda c: 0.09 < c.z < 0.93 and abs(c.x) < 0.3 and c.y > -0.2)
kill(bpy.data.objects["Jules_TeeCollar"], lambda c: c.y > -0.064)
bpy.ops.wm.save_mainfile()
