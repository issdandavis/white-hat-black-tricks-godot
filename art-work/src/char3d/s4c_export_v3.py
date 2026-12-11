"""v3 export for any character on this pipeline (Jules, Mara): bake the procedural materials to textures and export
<char>.glb with skin, rig, 38 blend shapes, hair cards, brow strands and the mocap clips.
v3 changes: the face has its own 2K set (<pre>_face_albedo/normal/rough/sss.png; sss = redness/subsurface mask),
the hair cards keep their colour+alpha and strand normal map (the anisotropy flow map ships as a loose PNG for Godot).
usage: copy <char>_build_v3.blend to a throwaway file IN THE SAME FOLDER (texture paths are relative), then
  blender -b that_copy.blend --python s4c_export_v3.py ; delete the copy. Never save the blend after this: it is destructive."""
import bpy, os, json
D = os.path.dirname(bpy.data.filepath)
TEX = os.path.join(D, "textures")
rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_Rig")][0]; PRE = rig.name[:-4]; ch = PRE.lower()
sc = bpy.context.scene
# Fix (Dec 5): a copy of the blend outside characters/3d lost the relative //textures paths, so the eyes and brows exported with NO texture (white in Godot).
bpy.ops.file.make_paths_absolute()
_bad = [i.name for i in bpy.data.images if i.source == "FILE" and (i.size[0] <= 4 or not os.path.exists(bpy.path.abspath(i.filepath)))]
if _bad: raise SystemExit("EXPORT ABORT: missing textures: %s (run from a copy inside characters/3d/)" % _bad)
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1
sc.render.bake.margin = 8
sc.render.fps = 30; sc.render.fps_base = 1.0
for o in list(bpy.data.objects):
    if o.name.startswith(PRE + "_Cornea") or o.name.startswith(PRE + "_Skateboard"):
        bpy.data.objects.remove(o)

def glb_mat(src, imgs):
    gm = bpy.data.materials.new(src.name + "_GLB"); gm.use_nodes = True
    g = gm.node_tree; P = g.nodes["Principled BSDF"]
    sp = src.node_tree.nodes.get("Principled BSDF")
    for key in ("Roughness", "Metallic", "Alpha", "Specular IOR Level"):
        if sp is not None: P.inputs[key].default_value = sp.inputs[key].default_value
    if "albedo" in imgs:
        t = g.nodes.new("ShaderNodeTexImage"); t.image = imgs["albedo"]; g.links.new(t.outputs[0], P.inputs["Base Color"])
    if "normal" in imgs:
        t = g.nodes.new("ShaderNodeTexImage"); t.image = imgs["normal"]
        nm = g.nodes.new("ShaderNodeNormalMap"); g.links.new(t.outputs[0], nm.inputs["Color"]); g.links.new(nm.outputs[0], P.inputs["Normal"])
    if "rough" in imgs:
        t = g.nodes.new("ShaderNodeTexImage"); t.image = imgs["rough"]
        sep = g.nodes.new("ShaderNodeSeparateColor"); g.links.new(t.outputs[0], sep.inputs[0]); g.links.new(sep.outputs[1], P.inputs["Roughness"])
    return gm

def bake_obj(oname, size, passes, face_size=2048):
    o = bpy.data.objects.get(oname)
    if o is None: return
    if not o.data.uv_layers:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=0.02); bpy.ops.object.mode_set(mode="OBJECT")
    slots = list(o.data.materials)
    per = []   # (material, file stem, size, passes)
    for i, m in enumerate(slots):
        if m is None: continue
        if m.name == PRE + "_Face":
            per.append((m, f"{ch}_face", face_size, passes + ["sss"]))
        elif i == 0:
            per.append((m, oname.lower(), size, passes))
    allp = []
    for _, _, _, ps in per:
        for p in ps:
            if p not in allp: allp.append(p)
    imgs = {m.name: {} for m, _, _, _ in per}
    for p in allp:
        nodes = []
        for m, stem, sz, ps in per:
            img = bpy.data.images.new(f"{stem}_{p}" if p in ps else f"_scratch_{stem}_{p}", sz, sz, alpha=False, float_buffer=(p == "normal"))
            if p != "albedo": img.colorspace_settings.name = "Non-Color"
            nt = m.node_tree; node = nt.nodes.new("ShaderNodeTexImage"); node.image = img
            for n in nt.nodes: n.select = False
            node.select = True; nt.nodes.active = node; nodes.append((m, node, img, stem, p in ps))
        restore = []
        if p == "sss":
            # bake the redness mask as emission: swap the output link temporarily
            for m, _, _, _, _ in nodes:
                nt = m.node_tree; out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
                old = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
                em = nt.nodes.new("ShaderNodeEmission")
                mask = nt.nodes.get("REDNESS_MASK")
                if mask: nt.links.new(mask.outputs[0], em.inputs["Color"])
                else: em.inputs["Color"].default_value = (0, 0, 0, 1)
                nt.links.new(em.outputs[0], out.inputs["Surface"]); restore.append((nt, out, old, em))
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        if p == "albedo": bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_clear=True)
        elif p == "normal": bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", use_clear=True)
        elif p == "rough": bpy.ops.object.bake(type="ROUGHNESS", use_clear=True)
        elif p == "sss": bpy.ops.object.bake(type="EMIT", use_clear=True)
        for nt, out, old, em in restore:
            if old: nt.links.new(old, out.inputs["Surface"])
            nt.nodes.remove(em)
        for m, node, img, stem, keep in nodes:
            m.node_tree.nodes.remove(node)
            if keep:
                img.filepath_raw = os.path.join(TEX, f"{stem}_{p}.png"); img.file_format = "PNG"; img.save()
                imgs[m.name][p] = img; print("BAKED", stem, p)
            else:
                bpy.data.images.remove(img)
    for i, m in enumerate(slots):
        if m is not None and m.name in imgs:
            o.data.materials[i] = glb_mat(m, imgs[m.name])

bake_obj(PRE + "_Body", 2048, ["albedo", "normal", "rough"])
for part, sz in (("Hoodie", 1024), ("Jeans", 1024), ("Top", 1024), ("Pants", 1024), ("Shoes", 1024), ("Hair", 1024), ("Cap", 1024), ("Apron", 1024), ("Vest", 1024), ("Mustache", 512)):
    bake_obj(PRE + "_" + part, sz, ["albedo", "normal"])
bake_obj(PRE + "_Mouth", 512, ["albedo"])

# flat-colour parts: copy the colour into a plain glTF material (procedural noise can't export)
for m in bpy.data.materials:
    if m.name.endswith("_GLB") or not m.use_nodes: continue
    P = m.node_tree.nodes.get("Principled BSDF")
    if P and P.inputs["Base Color"].is_linked:
        link = P.inputs["Base Color"].links[0]
        if link.from_node.type != "TEX_IMAGE":
            col = None
            for inp in link.from_node.inputs:
                if inp.type == "RGBA" and not inp.is_linked:
                    col = tuple(inp.default_value); break
            m.node_tree.links.remove(link)
            if col: P.inputs["Base Color"].default_value = col
    if P and P.inputs["Normal"].is_linked and P.inputs["Normal"].links[0].from_node.type == "BUMP":
        m.node_tree.links.remove(P.inputs["Normal"].links[0])
# hair cards: keep colour/alpha + strand normal; anisotropy links don't export, drop them
hc = bpy.data.materials.get(PRE + "_HairCards")
if hc:
    P = hc.node_tree.nodes["Principled BSDF"]
    for nm in ("Anisotropic", "Anisotropic Rotation", "Tangent"):
        for l in list(P.inputs[nm].links): hc.node_tree.links.remove(l)
    P.inputs["Anisotropic"].default_value = 0.0
if rig.animation_data:
    rig.animation_data.action = None
    for t in rig.animation_data.nla_tracks: t.mute = True
bpy.ops.object.select_all(action="SELECT")
out = os.path.join(D, ch + ".glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False, export_apply=True, export_morph=True,
                          export_morph_normal=False, export_skins=True, export_animations=True, export_animation_mode="ACTIONS",
                          export_force_sampling=True, export_frame_range=False, export_image_format="AUTO", export_try_sparse_sk=True)
keys = {o.name: [k.name for k in o.data.shape_keys.key_blocks[1:]] for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys}
dg = bpy.context.evaluated_depsgraph_get(); tris = {}
for o in bpy.data.objects:
    if o.type == "MESH":
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tris[o.name] = len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
acts = {a.name: [int(a.frame_range[0]), int(a.frame_range[1])] for a in bpy.data.actions if a.name.startswith(ch + "_")}
json.dump({"version": 3, "blend_shapes": keys, "triangles_evaluated": tris, "total_triangles": sum(tris.values()),
           "animations_30fps": acts}, open(os.path.join(D, ch + "_glb_info.json"), "w"), indent=1)
print("EXPORTED", out, os.path.getsize(out), "tris", sum(tris.values()))
