"""Bake the procedural materials to textures and export a game-ready jules.glb with skin, rig and blend shapes.
usage: blender -b jules_build.blend --python s4_export.py
"""
import bpy, os, json
D = os.path.dirname(bpy.data.filepath)
TEX = os.path.join(D, "textures")
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1
sc.render.bake.margin = 8

for o in list(bpy.data.objects):
    if o.name.startswith("Jules_Cornea"):
        bpy.data.objects.remove(o)

def bake_obj(oname, size, passes):
    o = bpy.data.objects[oname]
    if not o.data.uv_layers:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=0.02); bpy.ops.object.mode_set(mode="OBJECT")
    src = o.data.materials[0]
    imgs = {}
    for p in passes:
        img = bpy.data.images.new(f"{oname}_{p}", size, size, alpha=False, float_buffer=(p == "normal"))
        if p != "albedo":
            img.colorspace_settings.name = "Non-Color"
        imgs[p] = img
    nt = src.node_tree
    for p, img in imgs.items():
        node = nt.nodes.new("ShaderNodeTexImage"); node.image = img
        for n in nt.nodes: n.select = False
        node.select = True; nt.nodes.active = node
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        if p == "albedo":
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_clear=True)
        elif p == "normal":
            bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", use_clear=True)
        elif p == "rough":
            bpy.ops.object.bake(type="ROUGHNESS", use_clear=True)
        img.filepath_raw = os.path.join(TEX, f"{oname.lower()}_{p}.png"); img.file_format = "PNG"
        img.save()
        nt.nodes.remove(node)
        print("BAKED", oname, p)
    # game material
    gm = bpy.data.materials.new(src.name + "_GLB"); gm.use_nodes = True
    g = gm.node_tree; P = g.nodes["Principled BSDF"]
    sp = src.node_tree.nodes.get("Principled BSDF")
    for key in ("Roughness", "Metallic", "Alpha", "Specular IOR Level"):
        if sp is not None:
            P.inputs[key].default_value = sp.inputs[key].default_value
    if "albedo" in imgs:
        t = g.nodes.new("ShaderNodeTexImage"); t.image = imgs["albedo"]; g.links.new(t.outputs[0], P.inputs["Base Color"])
    if "normal" in imgs:
        t = g.nodes.new("ShaderNodeTexImage"); t.image = imgs["normal"]
        nm = g.nodes.new("ShaderNodeNormalMap"); g.links.new(t.outputs[0], nm.inputs["Color"]); g.links.new(nm.outputs[0], P.inputs["Normal"])
    if "rough" in imgs:
        t = g.nodes.new("ShaderNodeTexImage"); t.image = imgs["rough"]
        # glTF reads roughness from the G channel of a metallic-roughness texture
        sep = g.nodes.new("ShaderNodeSeparateColor"); g.links.new(t.outputs[0], sep.inputs[0]); g.links.new(sep.outputs[1], P.inputs["Roughness"])
    o.data.materials[0] = gm

bake_obj("Jules_Body", 2048, ["albedo", "normal", "rough"])
bake_obj("Jules_Hoodie", 1024, ["albedo", "normal"])
bake_obj("Jules_Jeans", 1024, ["albedo", "normal"])
bake_obj("Jules_Shoes", 1024, ["albedo", "normal"])
bake_obj("Jules_Hair", 1024, ["albedo", "normal"])
bake_obj("Jules_Cap", 1024, ["albedo", "normal"])
bake_obj("Jules_Mouth", 512, ["albedo"])

# flat-colour parts: copy the colour into a plain glTF material (procedural noise can't export)
for m in bpy.data.materials:
    if m.name.endswith("_GLB") or not m.use_nodes: continue
    P = m.node_tree.nodes.get("Principled BSDF")
    if P and P.inputs["Base Color"].is_linked:
        # keep images (eye, brows); drop procedural colour links
        link = P.inputs["Base Color"].links[0]
        if link.from_node.type != "TEX_IMAGE":
            # keep the material's main colour: first unlinked colour input on the procedural mix node
            col = None
            for inp in link.from_node.inputs:
                if inp.type == "RGBA" and not inp.is_linked:
                    col = tuple(inp.default_value); break
            m.node_tree.links.remove(link)
            if col:
                P.inputs["Base Color"].default_value = col
                print("FLATCOL", m.name, [round(c, 3) for c in col])
    if P and P.inputs["Normal"].is_linked and P.inputs["Normal"].links[0].from_node.type == "BUMP":
        m.node_tree.links.remove(P.inputs["Normal"].links[0])
# eye colour back to the painted texture's sRGB space for export
eye = bpy.data.images.get("jules_eye_albedo")
# brows/lashes: alpha
for nm in ("Jules_Brows", "Jules_Lashes"):
    m = bpy.data.materials.get(nm)
    if m:
        m.blend_method = "HASHED" if hasattr(m, "blend_method") else None

bpy.ops.object.select_all(action="SELECT")
out = os.path.join(D, "jules.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False, export_apply=True, export_morph=True,
                          export_morph_normal=False, export_skins=True, export_animations=False, export_image_format="AUTO",
                          export_try_sparse_sk=True)
keys = {}
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.shape_keys:
        keys[o.name] = [k.name for k in o.data.shape_keys.key_blocks[1:]]
tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH"}
json.dump({"blend_shapes": keys, "triangles_before_modifiers": tris, "total_triangles_before_modifiers": sum(tris.values())},
          open(os.path.join(D, "jules_glb_info.json"), "w"), indent=1)
print("EXPORTED", out, os.path.getsize(out))
