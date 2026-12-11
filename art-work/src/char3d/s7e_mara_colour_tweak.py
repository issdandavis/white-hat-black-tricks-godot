"""Mara colour tweak after the first renders (already folded into s2m for rebuilds): darker plum jeans. Superseded by s7f_mara_jeans_indigo.py (Peyton, Dec 4: dark indigo, not plum)."""
import bpy
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]
nt = bpy.data.materials["Mara_Pants"].node_tree
for n in nt.nodes:
    if n.type == "MIX" and n.data_type == "RGBA":
        n.inputs[6].default_value = lin("#33222F"); n.inputs[7].default_value = lin("#3E2A3B"); print("PANTS colour")
    if n.type == "BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked:
        n.inputs["Base Color"].default_value = lin("#33222F")
bpy.ops.wm.save_mainfile()
