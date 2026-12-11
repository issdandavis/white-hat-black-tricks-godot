"""Mara fix: softer apron skirt weights (less thigh follow, wider blend across the middle) so the skirt doesn't pinch
between the legs when walking. Same rule as apron_weights() in s2m_build_mara.py (already updated there)."""
import bpy, numpy as np, math
ap = bpy.data.objects["Mara_Apron"]; pk = bpy.data.objects["Mara_ApronPocket"]
top_z = max((ap.matrix_world @ v.co).z for v in ap.data.vertices)
waist_z = max((pk.matrix_world @ v.co).z for v in pk.data.vertices) + 0.035
for o in (ap, pk):
    for nm in ("spine_03", "spine_02", "spine_01", "pelvis", "thigh_l", "thigh_r"):
        if o.vertex_groups.get(nm): o.vertex_groups.remove(o.vertex_groups[nm])
    G = {nm: o.vertex_groups.new(name=nm) for nm in ("spine_03", "spine_02", "spine_01", "pelvis", "thigh_l", "thigh_r")}
    for v in o.data.vertices:
        p = o.matrix_world @ v.co; z, x = p.z, p.x
        if z > waist_z + 0.02:
            t = float(np.clip((z - (waist_z + 0.02)) / max(0.01, top_z - waist_z - 0.02), 0, 1))
            G["spine_03"].add([v.index], t, "REPLACE"); G["spine_02"].add([v.index], (1 - t) * 0.7, "REPLACE"); G["spine_01"].add([v.index], (1 - t) * 0.3, "REPLACE")
        else:
            wt = float(np.clip((waist_z - 0.08 - z) / 0.40, 0, 0.35))
            s = float(np.clip(x / 0.16, -1, 1)); s = 0.5 + 0.5 * math.sin(s * math.pi / 2)
            G["pelvis"].add([v.index], 1 - wt, "REPLACE")
            if wt > 0:
                G["thigh_l"].add([v.index], wt * s, "REPLACE"); G["thigh_r"].add([v.index], wt * (1 - s), "REPLACE")
print("APRON weights", round(top_z, 3), round(waist_z, 3))
bpy.ops.wm.save_mainfile()
