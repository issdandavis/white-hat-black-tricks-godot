"""Mara: slide the scalp-hair shell's forehead edge back under the cards so it does not read as a blunt brown headband.
Does not delete coverage (Peyton: soften the bangs). Re-runnable: skip if already marked."""
import bpy, numpy as np
from mathutils import Vector
rig = bpy.data.objects["Mara_Rig"]
e = rig.matrix_world @ rig.data.bones["eye.L"].head_local
tie = bpy.data.objects["Mara_HairTie"]
tie_c = Vector(np.array([tie.matrix_world @ v.co for v in tie.data.vertices]).mean(0))
o = bpy.data.objects["Mara_Hair"]
if o.get("front_tucked"):
    print("HAIR SHELL already tucked")
else:
    mw = o.matrix_world; mwi = mw.inverted()
    n = 0
    for v in o.data.vertices:
        p = mw @ v.co
        if p.y < e.y + 0.048 and p.z < e.z + 0.070:
            d = tie_c - p
            d.z *= 0.55
            if d.length < 1e-8: continue
            how = 0.012 + 0.012 * min(1.0, max(0.0, (e.y + 0.020 - p.y) / 0.06))
            v.co = mwi @ (p + d.normalized() * how)
            n += 1
    o.data.update(); o["front_tucked"] = 1
    print("HAIR SHELL tucked", n)
    bpy.ops.wm.save_mainfile()
