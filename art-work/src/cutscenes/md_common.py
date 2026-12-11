"""Moving-day test: shared Blender helpers (Blender 5.3 headless).
Coordinates: pass GAME coordinates (Godot: x right, y up, z toward the street). g() maps them to Blender (x, -z, y).
"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler

A = "/workspace/college-hacker-game/art-work"
WORK = "/workspace/cs_moving_day_work"
TEX = WORK + "/tex"
CITY = A + "/city/textures_2k/"
INT = A + "/city/interiors/"

def C(h, a=1.0):
    h = h.lstrip("#"); r, gg, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(gg), f(b))

def g(x, y=None, z=None):
    if y is None: x, y, z = x
    return Vector((x, -z, y))

# ---------------------------------------------------------------- materials
_mc = {}
def _img(path, nonc=False):
    im = bpy.data.images.load(path, check_existing=True)
    if nonc: im.colorspace_settings.name = "Non-Color"
    return im

def mat(name, color=(0.8, 0.8, 0.8), rough=0.85, emit=None, emit_strength=1.0, tex=None, tile=2.5, tint=None, alpha_tex=None, metal=0.0, image=None, spec=0.35):
    """tex = folder name in city/textures_2k (Poly Haven CC0), world-metric box projection. image = full path (our own PNG).
    emit = rgb: unlit-ish glow. alpha_tex = sign png with alpha."""
    key = (name, tuple(color), rough, emit, emit_strength, tex, tile, tint, alpha_tex, image)
    if key in _mc: return _mc[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs[0])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    try: bs.inputs["Specular IOR Level"].default_value = spec
    except Exception: pass
    base = (*color[:3], 1)
    if tex:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1 / tile)
        it = nt.nodes.new("ShaderNodeTexImage"); it.projection = "BOX"; it.projection_blend = 0.2
        it.image = _img(tex if tex.startswith("/") else f"{CITY}{tex}/{tex}_diff_2k.jpg")
        nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], it.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1.0
        nt.links.new(it.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*(tint or color)[:3], 1)
        nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    elif image or alpha_tex:
        p = image or f"{TEX}/{alpha_tex}.png"
        it = nt.nodes.new("ShaderNodeTexImage"); it.image = _img(p); it.interpolation = "Smart"
        it.extension = "CLIP" if alpha_tex else "REPEAT"
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["UV"], it.inputs[0])
        if emit is not None or alpha_tex:
            # unlit picture (interior card, sign) : emission = picture, alpha from the picture
            em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(it.outputs[0], em.inputs[0]); em.inputs[1].default_value = emit_strength
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mixs = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(it.outputs[1], mixs.inputs[0]); nt.links.new(tr.outputs[0], mixs.inputs[1]); nt.links.new(em.outputs[0], mixs.inputs[2])
            if image and not alpha_tex:    # opaque picture: no alpha
                nt.links.new(em.outputs[0], out.inputs[0])
            else:
                nt.links.new(mixs.outputs[0], out.inputs[0])
            return _mc.setdefault(key, m)
        nt.links.new(it.outputs[0], bs.inputs["Base Color"])
    else:
        bs.inputs["Base Color"].default_value = base
    if emit is not None:
        bs.inputs["Emission Color"].default_value = (*emit[:3], 1); bs.inputs["Emission Strength"].default_value = emit_strength
    _mc[key] = m
    return m

# ---------------------------------------------------------------- geometry
def _link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o); return o

def box(name, center, size, m, rot=(0, 0, 0), idx=0, bevel=0.0):
    """center/size in GAME coords (size = x,y,z extents). rot in degrees about game axes (x,y,z) -> applied as Blender euler after axis map."""
    sx, sy, sz = size[0], size[2], size[1]            # blender x, y(depth), z(up)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES")
    bm.to_mesh(me); bm.free()
    # box-UV for picture materials
    me.uv_layers.new(name="UVMap")
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            c = l.vert.co
            if abs(n.y) > 0.5: l[uvl].uv = (c.x / sx + 0.5, c.z / sz + 0.5)
            elif abs(n.x) > 0.5: l[uvl].uv = (c.y / sy + 0.5, c.z / sz + 0.5)
            else: l[uvl].uv = (c.x / sx + 0.5, c.y / sy + 0.5)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); _link(o)
    o.location = g(center)
    o.rotation_euler = Euler((math.radians(rot[0]), math.radians(-rot[2]), math.radians(rot[1])), "XYZ")
    me.materials.append(m); o.pass_index = idx
    for p in me.polygons: p.use_smooth = False
    return o

def cyl(name, center, r, h, m, axis="y", seg=20, idx=0, r2=None):
    """axis: 'y' = upright (game y), 'x' or 'z' lie flat."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); _link(o); o.location = g(center)
    if axis == "x": o.rotation_euler = (0, math.radians(90), 0)
    elif axis == "z": o.rotation_euler = (math.radians(90), 0, 0)
    me.materials.append(m); o.pass_index = idx
    for p in me.polygons: p.use_smooth = True
    return o

def quad(name, center, w, h, m, facing="z+", idx=0):
    """vertical picture plane. facing is the GAME direction the picture faces: z+ (street side), z-, x+, x-."""
    me = bpy.data.meshes.new(name)
    hw, hh = w / 2, h / 2
    me.from_pydata([(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UVMap"); uv = me.uv_layers.active.data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = c
    o = bpy.data.objects.new(name, me); _link(o); o.location = g(center)
    # base plane faces -Y blender (toward the street, game z+); rotate about Z for the others
    rz = {"z+": 0, "z-": 180, "x+": 90, "x-": -90}[facing]
    # plane normal initially points -Y? from_pydata with these verts winds to +Y... set explicitly:
    o.rotation_euler = (0, 0, math.radians(rz))
    me.materials.append(m); o.pass_index = idx
    return o

def plane_floor(name, x0, x1, z0, z1, y, m, idx=0):
    """horizontal slab top at game y (thin), game x/z ranges."""
    return box(name, ((x0 + x1) / 2, y - 0.05, (z0 + z1) / 2), (x1 - x0, 0.1, z1 - z0), m, idx=idx)

# ---------------------------------------------------------------- lights / world / camera
def clear_lights():
    for o in list(bpy.data.objects):
        if o.type in ("LIGHT",): bpy.data.objects.remove(o)

def add_sun(name, elev_deg, azim_deg, power, color, angle=2.0):
    """azim_deg: compass-style, the direction the sun sits at, in GAME terms: 0 = +x (east), 90 = +z (south of the block / street side),
    180 = -x (west), 270 = -z (north). The light travels from there toward the scene."""
    L = bpy.data.lights.new(name, "SUN"); L.energy = power; L.color = color; L.angle = math.radians(angle)
    o = bpy.data.objects.new(name, L); _link(o)
    az = math.radians(azim_deg); el = math.radians(elev_deg)
    gd = Vector((math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)))   # game vector TOWARD the sun
    toward = g(gd) - g(0, 0, 0)
    o.rotation_euler = (-toward).to_track_quat("-Z", "Y").to_euler()
    return o

def add_area(name, loc_g, target_g, power, size, color=(1, 1, 1), shape="DISK"):
    L = bpy.data.lights.new(name, "AREA"); L.energy = power; L.size = size; L.color = color
    try: L.shape = shape
    except Exception: pass
    o = bpy.data.objects.new(name, L); _link(o); o.location = g(loc_g)
    o.rotation_euler = (g(target_g) - g(loc_g)).to_track_quat("-Z", "Y").to_euler()
    return o

def add_point(name, loc_g, power, color, radius=0.15):
    L = bpy.data.lights.new(name, "POINT"); L.energy = power; L.color = color; L.shadow_soft_size = radius
    o = bpy.data.objects.new(name, L); _link(o); o.location = g(loc_g); return o

def world_sky(elev_deg=9, azim_deg=200, strength=0.35, tint=(1, 1, 1), sun_disc=False):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky"); bg = nt.nodes.new("ShaderNodeBackground"); wo = nt.nodes.new("ShaderNodeOutputWorld")
    sky.sky_type = "MULTIPLE_SCATTERING"; sky.sun_elevation = math.radians(elev_deg); sky.sun_disc = sun_disc
    # nishita rotation: game azimuth -> blender
    sky.sun_rotation = math.radians(azim_deg - 90)
    sky.air_density = 1.4; sky.aerosol_density = 2.2
    bg.inputs[1].default_value = strength
    if tint != (1, 1, 1):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
        nt.links.new(sky.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); nt.links.new(mx.outputs[2], bg.inputs[0])
    else:
        nt.links.new(sky.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], wo.inputs[0])

def world_flat(color, strength=1.0):
    sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground"); wo = nt.nodes.new("ShaderNodeOutputWorld")
    bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength; nt.links.new(bg.outputs[0], wo.inputs[0])

def camera(loc_g, target_g, lens=28, sensor=36.0, roll_deg=0.0, shift_y=0.0, dof=None, name="Cam"):
    C = bpy.data.cameras.new(name); C.lens = lens; C.sensor_width = sensor; C.shift_y = shift_y
    C.clip_end = 600
    if dof:
        C.dof.use_dof = True; C.dof.focus_distance = dof[0]; C.dof.aperture_fstop = dof[1]
    o = bpy.data.objects.new(name, C); _link(o)
    o.location = g(loc_g)
    d = g(target_g) - g(loc_g)
    q = d.to_track_quat("-Z", "Y")
    if roll_deg:
        q = q @ Euler((0, 0, math.radians(roll_deg)), "XYZ").to_quaternion()
    o.rotation_euler = q.to_euler()
    bpy.context.scene.camera = o
    return o

# ---------------------------------------------------------------- rendering with passes -> npy
def setup_render(w, h, samples=96, transparent=True):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4
    sc.cycles.sample_clamp_indirect = 8
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "16"
    vl = sc.view_layers[0]
    vl.use_pass_z = True; vl.use_pass_normal = True; vl.use_pass_object_index = True
    vl.use_pass_diffuse_color = True; vl.use_pass_shadow = True; vl.use_pass_emit = True
    vl.use_pass_diffuse_direct = True; vl.use_pass_diffuse_indirect = True; vl.use_pass_ambient_occlusion = False
    return sc

def camera_meta(tag, sun_az=None, sun_el=None, passes_dir=WORK + "/passes"):
    """horizon row and sun screen position, so the 2D paint pass can put the sky, mountains and glow where the 3D camera says"""
    import json
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    sc = bpy.context.scene; cam = sc.camera; W, H = sc.render.resolution_x, sc.render.resolution_y
    fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); hz = Vector((fwd.x, fwd.y, 0)).normalized()
    p = world_to_camera_view(sc, cam, cam.location + hz * 10000.0)
    meta = {"w": W, "h": H, "horizon_row": float((1 - p.y) * H), "lens": cam.data.lens, "roll": 0}
    if sun_az is not None:
        az = math.radians(sun_az); el = math.radians(sun_el)
        gd = Vector((math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)))
        q = world_to_camera_view(sc, cam, cam.location + g(gd) * 10000.0)
        meta["sun_xy"] = [float(q.x * W), float((1 - q.y) * H)]; meta["sun_in_front"] = bool(q.z > 0)
    json.dump(meta, open(f"{passes_dir}/{tag}_meta.json", "w")); print("META", meta)

def render_with_passes(tag, passes_dir=WORK + "/passes"):
    """Render a still and also dump float passes (npy) via EXR files made by the compositor."""
    sc = bpy.context.scene
    os.makedirs(passes_dir, exist_ok=True)
    ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    sc.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    names = {"Image": "image", "Alpha": "alpha", "Depth": "depth", "Normal": "normal", "Object Index": "index", "Diffuse Color": "albedo",
             "Diffuse Direct": "ddir", "Diffuse Indirect": "dind"}
    fo = ng.nodes.new("CompositorNodeOutputFile")
    fo.directory = passes_dir; fo.file_name = tag + "_"
    fo.format.media_type = "IMAGE"; fo.format.file_format = "OPEN_EXR"; fo.format.color_depth = "32"
    sock = {}
    for k, v in names.items():
        if k not in rl.outputs: print("MISSING PASS", k); continue
        fo.file_output_items.new("RGBA" if k in ("Image", "Diffuse Color", "Diffuse Direct", "Diffuse Indirect", "Normal") else "FLOAT", v)
    # link by order
    items = [v for k, v in names.items() if k in rl.outputs]
    for i, (k, v) in enumerate([(k, v) for k, v in names.items() if k in rl.outputs]):
        ng.links.new(rl.outputs[k], fo.inputs[i])
    comp = ng.nodes.new("CompositorNodeComposite") if "CompositorNodeComposite" in dir(bpy.types) else None
    bpy.ops.render.render(write_still=False)
    print("rendered", tag)
    out = {}
    import glob
    for k, v in names.items():
        fs = glob.glob(f"{passes_dir}/{tag}_{v}*.exr")
        if not fs: print("no file for", v); continue
        im = bpy.data.images.load(fs[0]); w, h = im.size
        arr = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, im.channels)[::-1]
        out[v] = arr
        np.save(f"{passes_dir}/{tag}_{v}.npy", arr)
        bpy.data.images.remove(im)
        os.remove(fs[0])
    print("WROTE passes", tag, {k: v.shape for k, v in out.items()})
    return out
