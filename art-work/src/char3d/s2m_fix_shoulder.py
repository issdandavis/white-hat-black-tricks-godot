"""Mara fix: skin peeked through the top at the shoulder line (a light sliver in the hero shot). Push the top out 4 mm there."""
import bpy, numpy as np
o = bpy.data.objects["Mara_Top"]; mw = o.matrix_world; mwi = mw.inverted(); R = mw.to_3x3()
rig = bpy.data.objects["Mara_Rig"]; nz = (rig.matrix_world @ rig.data.bones["neck_01"].head_local).z
n = 0
for v in o.data.vertices:
    p = mw @ v.co
    if 0.06 < abs(p.x) < 0.21 and nz - 0.07 < p.z < nz + 0.03:
        v.co = mwi @ (p + (R @ v.normal).normalized() * 0.004); n += 1
o.data.update(); print("SHOULDER pushed", n, "neck z", round(nz, 3))
bpy.ops.wm.save_mainfile()
