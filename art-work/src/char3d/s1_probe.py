import bpy, sys
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 1.0, "age": 0.43, "muscle": 0.62, "weight": 0.45, "proportions": 0.75, "height": 0.62})
macro["race"] = {"african": 0.55, "caucasian": 0.3, "asian": 0.15}
h = HumanService.create_human(mask_helpers=False, macro_detail_dict=macro)
import numpy as np
me = h.data
co = np.array([v.co for v in me.vertices])
print("NVERT", len(co), "bbox", co.min(0), co.max(0))
gi = {g.index: g.name for g in h.vertex_groups}
print("groups", [g.name for g in h.vertex_groups][:200])
print("shapekeys", [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else None)
bpy.ops.wm.save_as_mainfile(filepath="/tmp/probe.blend")
