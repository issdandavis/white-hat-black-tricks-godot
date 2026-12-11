"""Render turnaround / expression sheet shots of jules_build.blend with Cycles (CPU).
usage: blender -b jules_build.blend --python s3_render.py -- <shot> [samples] [res%]
shots: test_body, test_face, turn, expr, hero
"""
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SHOT = argv[0] if argv else "test_face"
SAMPLES = int(argv[1]) if len(argv) > 1 else 48
PCT = int(argv[2]) if len(argv) > 2 else 100
rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_Rig")][0]; PRE = rig.name[:-4]
OUTDIR = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath), "../renders" if PRE == "Jules" else "../renders/" + PRE.lower()))
OUTDIR = os.environ.get("OUTDIR", OUTDIR)
os.makedirs(OUTDIR, exist_ok=True)
# face cameras were set up on Jules (eyes at z 1.687, face front y -0.13): shift them to this character's eyes
_eb = rig.data.bones.get("eye.L")
FACE_DZ = ((rig.matrix_world @ _eb.head_local).z - 1.6872) if _eb else 0.0
FACE_DY = ((rig.matrix_world @ _eb.head_local).y + 0.1321) if _eb else 0.0
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.cycles.transmission_bounces = 8
sc.render.resolution_percentage = PCT
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast" if "AgX - Medium High Contrast" in [l for l in ("AgX - Medium High Contrast",)] else "None"
sc.render.film_transparent = False
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass

body = bpy.data.objects[PRE + "_Body"]
# subdivide the visible soft parts for the render only (no shape-key conflict at render time)
for nm in ("Body", "Hoodie", "Jeans", "Shoes", "Hair", "Cap", "Mouth", "Apron", "Top", "Pants", "HairBun"):
    o = bpy.data.objects.get(PRE + "_" + nm)
    if o and not any(m.type == "SUBSURF" for m in o.modifiers):
        m = o.modifiers.new("render_sub", "SUBSURF"); m.levels = 0; m.render_levels = 1

world = sc.world or bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes; wn.clear()
bg = wn.new("ShaderNodeBackground"); wo = wn.new("ShaderNodeOutputWorld")
world.node_tree.links.new(bg.outputs[0], wo.inputs[0])

def clear_lights():
    for o in list(bpy.data.objects):
        if o.type in ("LIGHT", "CAMERA") or o.name.startswith("Floor"):
            bpy.data.objects.remove(o)

def area(name, loc, target, power, size, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, "AREA"); L.energy = power; L.size = size; L.color = color
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o

def sun(name, rot_deg, power, color, angle=1.5):
    L = bpy.data.lights.new(name, "SUN"); L.energy = power; L.color = color; L.angle = math.radians(angle)
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot_deg]
    return o

def camera(loc, target, lens=85, dof=None):
    if Vector(target).z > 1.3 and (FACE_DZ or FACE_DY):   # a face shot: follow this character's eye height
        loc = Vector(loc) + Vector((0, FACE_DY, FACE_DZ)); target = Vector(target) + Vector((0, FACE_DY, FACE_DZ))
    C = bpy.data.cameras.new("Cam"); C.lens = lens
    if dof:
        C.dof.use_dof = True; C.dof.aperture_fstop = dof[1]; C.dof.focus_distance = dof[0]
    o = bpy.data.objects.new("Cam", C); sc.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    return o

def floor(col=(0.32, 0.30, 0.29, 1)):
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    f = bpy.context.active_object; f.name = "Floor"
    m = bpy.data.materials.new("FloorM"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = col; p.inputs["Roughness"].default_value = 0.7
    f.data.materials.append(m)

def studio(bgcol=(0.05, 0.055, 0.065, 1), key=1.0):
    clear_lights()
    bg.inputs[0].default_value = bgcol; bg.inputs[1].default_value = 1.0
    area("Key", (-1.6, -2.2, 2.4), (0, 0, 1.5), 110 * key, 1.4, (1.0, 0.94, 0.86))
    area("Fill", (2.0, -1.8, 1.6), (0, 0, 1.4), 30 * key, 2.0, (0.85, 0.92, 1.0))
    area("Rim", (0.8, 2.2, 2.4), (0, 0, 1.5), 120 * key, 1.0, (1.0, 0.97, 0.92))
    area("Rim2", (-1.2, 2.0, 2.0), (0, 0, 1.4), 80 * key, 1.0, (0.9, 0.95, 1.0))

def golden(sun_dir=(78, 0, 52)):
    clear_lights()
    # sky: warm horizon gradient via sky texture
    wn.clear()
    sky = wn.new("ShaderNodeTexSky"); bgn = wn.new("ShaderNodeBackground"); wo2 = wn.new("ShaderNodeOutputWorld")
    try:
        sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(9); sky.sun_rotation = math.radians(sun_dir[2] + 180)
    except Exception:
        pass
    world.node_tree.links.new(sky.outputs[0], bgn.inputs[0]); world.node_tree.links.new(bgn.outputs[0], wo2.inputs[0])
    bgn.inputs[1].default_value = 0.35
    sun("Sun", sun_dir, 4.5, (1.0, 0.72, 0.45), 1.2)
    area("Bounce", (0.5, -2.5, 0.4), (0, 0, 1.4), 90, 3.0, (1.0, 0.85, 0.7))

def pose_relaxed():
    """Put the rig in the mid-frame of idle_relaxed (hands at the sides)."""
    act = bpy.data.actions.get(PRE + "_idle_relaxed") or bpy.data.actions.get(PRE.lower() + "_idle_relaxed")
    if not act:
        print("NO ACTION", PRE + "_idle_relaxed"); return
    rig.animation_data_create(); rig.animation_data.action = act
    # mid-clip (frame 76) turns her head down the road and reads as a profile in the hero camera.
    # Frames near the loop ends look forward, hands still at her sides.
    lo, hi = int(act.frame_range[0]), int(act.frame_range[1])
    fr = 136 if hi >= 136 else lo
    sc.frame_set(fr)
    print("POSE", act.name, "frame", sc.frame_current)

def set_keys(vals):
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]:
                k.value = vals.get(k.name, 0.0)

def rotate_char(deg):
    rig.rotation_euler = (0, 0, math.radians(deg))

def render(name, rx, ry):
    sc.render.resolution_x = rx; sc.render.resolution_y = ry
    sc.render.filepath = os.path.join(OUTDIR, name)
    bpy.ops.render.render(write_still=True)
    print("WROTE", name)

EYE = Vector((0, -0.13, 1.69))
if SHOT == "test_face":
    studio(); floor()
    camera((0.25, -0.75, 1.71), (0, -0.09, 1.67), lens=85)
    render("test_face.png", 800, 800)
elif SHOT == "test_eye":
    studio(); floor()
    camera((0.05, -0.45, 1.69), (0.03, -0.13, 1.687), lens=100)
    render("test_eye.png", 700, 500)
elif SHOT == "test_back":
    studio(); floor()
    camera((1.2, 3.6, 1.3), (0, 0, 1.1), lens=50)
    render("test_back.png", 700, 900)
elif SHOT == "test_body":
    studio(); floor()
    camera((0.6, -4.2, 1.05), (0, 0, 0.92), lens=50)
    render("test_body.png", 700, 1000)
elif SHOT == "turn":
    studio(); floor()
    camera((0, -4.6, 1.0), (0, 0, 0.92), lens=55)
    for i, (deg, nm) in enumerate(((0, "front"), (-35, "three_quarter"), (-90, "side"), (180, "back"))):
        rotate_char(deg)
        render("turn_%d_%s.png" % (i, nm), 800, 1300)
    rotate_char(0)
elif SHOT == "expr":
    studio(key=1.0); floor()
    camera((0.16, -0.66, 1.72), (0, -0.09, 1.685), lens=70, dof=((Vector((0.16, -0.66, 1.72)) - Vector((0.02, -0.15, 1.69))).length, 5.6))
    E = {"neutral": {}, "smirk": {"exp_smirk": 1}, "laugh": {"exp_laugh": 1}, "shock": {"exp_shock": 1},
         "deadpan": {"exp_deadpan": 1}, "worried": {"exp_worried": 1}}
    only = argv[3] if len(argv) > 3 else None
    for nm, vals in E.items():
        if only and nm != only: continue
        set_keys(vals); render("expr_%s.png" % nm, 900, 900)
    set_keys({})
elif SHOT == "closeup":
    # tight warm close-up for before/after skin + hair checks
    golden((82, 0, 125))
    [n for n in wn if n.type == "BACKGROUND"][0].inputs[1].default_value = 0.12
    bpy.data.objects["Sun"].data.energy = 4.5; bpy.data.objects["Sun"].data.color = (1.0, 0.62, 0.36)
    area("SkyFill", (-1.6, -1.2, 2.2), (0, 0, 1.6), 60, 2.0, (0.55, 0.7, 1.0))
    floor((0.22, 0.2, 0.19, 1))
    if PRE in ("Mara", "Theo"):
        pose_relaxed(); set_keys({}); rotate_char(-12)
    else:
        rotate_char(-18)
    camera((0.20, -0.62, 1.70), (0.0, -0.10, 1.668), lens=105, dof=((Vector((0.20, -0.62, 1.70)) - Vector((0.03, -0.14, 1.68))).length, 5.6))
    render("closeup_face.png", 1200, 1200)
elif SHOT == "hero":
    golden((82, 0, 125))
    bgn_strength = [n for n in wn if n.type == "BACKGROUND"][0]; bgn_strength.inputs[1].default_value = 0.10
    bpy.data.objects["Sun"].data.energy = 5.0
    bpy.data.objects["Sun"].data.color = (1.0, 0.58, 0.30)
    bpy.data.objects["Bounce"].data.energy = 55
    bpy.data.objects["Bounce"].data.color = (1.0, 0.7, 0.5)
    area("SkyFill", (-1.6, -1.2, 2.2), (0, 0, 1.6), 60, 2.0, (0.55, 0.7, 1.0))
    floor((0.22, 0.2, 0.19, 1))
    if PRE in ("Mara", "Theo"):
        pose_relaxed(); set_keys({}); rotate_char(-14)   # relaxed idle, facing the camera, near-neutral (Peyton, Dec 4)
    else:
        rotate_char(-22); set_keys({"exp_smirk": 0.8})
    if PRE == "Theo":      # bust framing: long hair, collar and the gold cord stay in the picture (relaxed idle, a small smile)
        set_keys({"exp_smirk": 0.4}); rotate_char(-22)
        camera((0.55, -1.30, 1.74), (0.0, -0.06, 1.62), lens=75, dof=((Vector((0.55, -1.30, 1.74)) - Vector((0.03, -0.14, 1.72))).length, 3.2))
        render("hero_golden_hour.png", 1200, 1500)
    else:
        camera((0.42, -1.05, 1.66), (0.0, -0.08, 1.615), lens=80, dof=((Vector((0.42, -1.05, 1.66)) - Vector((0.03, -0.14, 1.68))).length, 4.0))
        render("hero_golden_hour.png", 1200, 1500)
