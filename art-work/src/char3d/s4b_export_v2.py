"""v2 export: bake the procedural materials (now with stronger pores, wrinkle lines and hoodie/jeans folds) to textures and
export a game-ready jules.glb with skin, rig, 38 blend shapes, hair cards, brow strands and 4 animations
(jules_idle, jules_walk, jules_run, jules_skate_push).
usage: copy jules_build_v2.blend to a throwaway file IN THE SAME FOLDER (texture paths are relative), then
  blender -b that_copy.blend --python s4b_export_v2.py ; delete the copy. Never save the blend after this: it is destructive.
"""
import bpy, os, json
D = "/workspace/college-hacker-game/art-work/characters/3d"
TEX = os.path.join(D, "textures")
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1
sc.render.bake.margin = 8
sc.render.fps = 30; sc.render.fps_base = 1.0   # the mocap clips are keyed at 30 fps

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

# hair cards / brow strands: painted alpha textures, alpha-clip in glTF (MASK) so Godot needs no TAA
for nm in ("Jules_HairCards", "Jules_BrowStrands"):
    m = bpy.data.materials.get(nm)
    if m and hasattr(m, "surface_render_method"):
        m.surface_render_method = "DITHERED"
    if m: print("HAIRMAT", nm)
rig = bpy.data.objects["Jules_Rig"]
if rig.animation_data:
    rig.animation_data.action = None
    for t in rig.animation_data.nla_tracks: t.mute = True
for f in ("cycle_fix",): pass
bpy.ops.object.select_all(action="SELECT")
out = os.path.join(D, "jules.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False, export_apply=True, export_morph=True,
                          export_morph_normal=False, export_skins=True, export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_range=False, export_image_format="AUTO",
                          export_try_sparse_sk=True)
keys = {}
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.shape_keys:
        keys[o.name] = [k.name for k in o.data.shape_keys.key_blocks[1:]]
dg = bpy.context.evaluated_depsgraph_get()
tris = {}
for o in bpy.data.objects:
    if o.type == "MESH":
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tris[o.name] = len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
acts = {a.name: [int(a.frame_range[0]), int(a.frame_range[1])] for a in bpy.data.actions if a.name.startswith("jules_")}
json.dump({"version": 2, "blend_shapes": keys, "triangles_evaluated": tris, "total_triangles": sum(tris.values()),
           "animations_30fps": acts},
          open(os.path.join(D, "jules_glb_info.json"), "w"), indent=1)
print("EXPORTED", out, os.path.getsize(out))
