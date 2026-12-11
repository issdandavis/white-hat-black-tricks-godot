import bpy
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]
nt = bpy.data.materials["Mara_Skin"].node_tree; t = lin("#985052")
for n in nt.nodes:
    if n.type == "MIX" and n.data_type == "RGBA" and all(abs(a - b) < 1e-3 for a, b in zip(n.inputs[7].default_value, t)):
        n.inputs[7].default_value = lin("#8C4A47"); print("LIPS colour set")
bpy.ops.wm.save_mainfile()
