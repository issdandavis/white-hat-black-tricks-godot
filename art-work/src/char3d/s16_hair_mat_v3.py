"""v3: hair-card material with strand detail and anisotropic shine. Swaps <Pre>_HairCards to <pre>_hair_cards_rgba/normal/flow.png:
colour + alpha, a strand normal map, and (Cycles) anisotropic specular whose direction follows each strand (from the flow map).
usage: blender -b <char>_build_v3.blend --python s16_hair_mat_v3.py   (saves)"""
import bpy, os, math
rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_Rig")][0]; PRE = rig.name[:-4]; ch = PRE.lower()
TEX = os.path.join(os.path.dirname(bpy.data.filepath), "textures")
m = bpy.data.materials[PRE + "_HairCards"]; nt = m.node_tree; N = nt.nodes; L = nt.links
for n in list(N):
    if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"): N.remove(n)
P = N["Principled BSDF"]
def img(name, noncolor=False):
    path = os.path.join(TEX, name)
    t = N.new("ShaderNodeTexImage")
    i = bpy.data.images.get(name)
    if i:
        i.filepath = path; i.reload()
    else:
        i = bpy.data.images.load(path, check_existing=True)
        if os.path.abspath(bpy.path.abspath(i.filepath)) != os.path.abspath(path):
            i.filepath = path; i.reload()
    t.image = i
    if noncolor: i.colorspace_settings.name = "Non-Color"
    t.interpolation = "Cubic"; return t
c = img(f"{ch}_hair_cards_rgba.png"); L.new(c.outputs["Color"], P.inputs["Base Color"]); L.new(c.outputs["Alpha"], P.inputs["Alpha"])
n = img(f"{ch}_hair_cards_normal.png", True); nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.25
L.new(n.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], P.inputs["Normal"])
f = img(f"{ch}_hair_cards_flow.png", True); sep = N.new("ShaderNodeSeparateColor"); L.new(f.outputs["Color"], sep.inputs[0])
def lin(sock, a, b):
    x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = a; x.inputs[2].default_value = b; L.new(sock, x.inputs[0]); return x.outputs[0]
fx, fy = lin(sep.outputs[0], 2.0, -1.0), lin(sep.outputs[1], 2.0, -1.0)
at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; L.new(fy, at.inputs[0]); L.new(fx, at.inputs[1])
rot = N.new("ShaderNodeMath"); rot.operation = "DIVIDE"; rot.inputs[1].default_value = 2 * math.pi; L.new(at.outputs[0], rot.inputs[0])
tg = N.new("ShaderNodeTangent"); tg.direction_type = "UV_MAP"; tg.uv_map = "UVMap"
P.inputs["Anisotropic"].default_value = 0.5
L.new(rot.outputs[0], P.inputs["Anisotropic Rotation"]); L.new(tg.outputs["Tangent"], P.inputs["Tangent"])
P.inputs["Roughness"].default_value = 0.80 if ch == "theo" else 0.72 if ch == "mara" else 0.7
P.inputs["Specular IOR Level"].default_value = 0.03 if ch in ("mara", "theo") else 0.1   # Mara: wide strips catch grazing light, keep the sheen low
try: P.inputs["Specular Tint"].default_value = (0.9, 0.75, 0.65, 1.0)
except Exception: pass
try: m.surface_render_method = "DITHERED"
except Exception: pass
print("HAIRMAT v3", m.name)
bpy.ops.wm.save_mainfile()
