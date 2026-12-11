import bpy
mat = bpy.data.materials["Mara_Skin"]
for x in mat.node_tree.nodes:
    if x.type == "MAP_RANGE" and abs(x.inputs["To Min"].default_value - 0.36) < 1e-3:
        x.inputs["To Min"].default_value = 0.44; x.inputs["To Max"].default_value = 0.60; print("SKIN roughness 0.44-0.60")
bpy.ops.wm.save_mainfile()
