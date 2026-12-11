"""Gus*: black leather work-shoe look. Darken the lofted soles (s5d makes a pale sneaker rubber) to a dark-brown rubber sole
and give the uppers a slight polish. usage: blender -b gus_build.blend --python s5g_sole_colour.py (saves)"""
import bpy
m = bpy.data.materials["Gus_Sole"]; P = m.node_tree.nodes["Principled BSDF"]
for l in list(P.inputs["Base Color"].links): m.node_tree.links.remove(l)
P.inputs["Base Color"].default_value = (0.022, 0.018, 0.016, 1); P.inputs["Roughness"].default_value = 0.78
print("FIX sole colour dark rubber")
bpy.ops.wm.save_mainfile()
