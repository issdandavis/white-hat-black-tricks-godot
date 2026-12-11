"""Render far-LOD billboard textures (side view, transparent) for fir_a, fir_b, alder -> props/textures/<id>_billboard.png.
Blender 5.3 Eevee, orthographic, uniform grey-white world light (reads as albedo with soft self-shadowing). Ours (project).
  /workspace/gamedev/bin/blender -b -P bake_billboards.py"""
import bpy, os, json, math
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for pid in ["fir_a", "fir_b", "alder"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(KIT, "props", pid + ".glb"))
    for ob in list(bpy.data.objects):
        if "colonly" in ob.name: bpy.data.objects.remove(ob)
    for m in bpy.data.materials:
        if m.name.startswith("fol_") and m.node_tree:
            b = m.node_tree.nodes.get("Principled BSDF")
            m.surface_render_method = "DITHERED"
    st = json.load(open(os.path.join(KIT, "props", pid + ".stats.json")))
    (x0, y0, z0), (x1, y1, z1) = st["bbox_blender_zup"]
    W = max(x1 - x0, y1 - y0) * 1.02; H = z1 * 1.01
    sc = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = max(W, H)
    cam.location = (0, -60, H / 2); cam.rotation_euler = (math.radians(90), 0, 0)
    W = max(abs(x0), abs(x1), abs(y0), abs(y1)) * 2.04      # centred on the trunk so the quad origin = trunk base
    sc.render.resolution_y = 512; sc.render.resolution_x = max(64, int(round(512 * W / H / 4)) * 4)
    cam.data.sensor_fit = "VERTICAL"; cam.data.ortho_scale = H
    W = H * sc.render.resolution_x / sc.render.resolution_y
    sc.render.engine = "BLENDER_EEVEE"; sc.render.film_transparent = True
    sc.eevee.taa_render_samples = 16
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.92, 0.95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = 1.2; sun.rotation_euler = (math.radians(35), 0, math.radians(20))
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    out = os.path.join(KIT, "props", "textures", pid + "_billboard.png"); sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    json.dump({"width_m": W, "height_m": H}, open(os.path.join(KIT, "props", "textures", pid + "_billboard.json"), "w"))
    print("BILLBOARD", pid, W, H)
