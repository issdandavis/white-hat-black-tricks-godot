import bpy
import math

# ==============================================================================
# 1. RENDER ENGINE & COLOR MANAGEMENT (CYCLES + AgX)
# ==============================================================================
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 4
scene.cycles.transmission_bounces = 8

# AgX handles high-contrast skin & rim highlights cleanly
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Punchy'
except Exception:
    pass
scene.view_settings.exposure = 0.0

# Subtle cool night/harbor ambient world
world = scene.world or bpy.data.worlds.new("CoverWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.04, 0.06, 0.10, 1.0)
    bg.inputs["Strength"].default_value = 0.25

# ==============================================================================
# 2. CINEMATIC LIGHTING RIG (WARM KEY / COOL FILL / RIM / CATCHLIGHT)
# ==============================================================================
def add_light(name, ltype, loc, rot_deg, energy, color, size=1.0, spread_deg=None):
    data = bpy.data.lights.new(name=name, type=ltype)
    data.energy = energy
    data.color = color
    if ltype == 'AREA':
        data.size = size
        if spread_deg is not None and hasattr(data, "spread"):
            data.spread = math.radians(spread_deg)
    elif ltype == 'SPOT':
        data.spot_size = math.radians(size)
        data.spot_blend = 0.35
    obj = bpy.data.objects.new(name=name, object_data=data)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = [math.radians(a) for a in rot_deg]
    return obj

# Clean up old cover lights if re-running
for n in ["Cover_Key", "Cover_Fill", "Cover_Rim", "Cover_EyeCatch"]:
    if n in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)

# Warm Key (45 deg side, slightly above eye level)
add_light(
    "Cover_Key", 'AREA',
    loc=(1.6, -1.5, 2.0), rot_deg=(65, 0, 45),
    energy=160.0, color=(1.0, 0.88, 0.72), size=1.1, spread_deg=85
)

# Cool Fill (low ratio, opposite side)
add_light(
    "Cover_Fill", 'AREA',
    loc=(-1.8, -1.4, 1.5), rot_deg=(75, 0, -50),
    energy=30.0, color=(0.68, 0.80, 1.0), size=2.0
)

# Crisp Rim / Hair Light (behind and above to catch flyaways & jawline)
add_light(
    "Cover_Rim", 'SPOT',
    loc=(-0.3, 1.8, 2.5), rot_deg=(-55, 0, 175),
    energy=280.0, color=(0.78, 0.88, 1.0), size=45
)

# Targeted Eye Catchlight (small bright softbox at 10-2 o'clock)
catch = add_light(
    "Cover_EyeCatch", 'AREA',
    loc=(0.55, -1.35, 1.85), rot_deg=(78, 0, 22),
    energy=18.0, color=(1.0, 1.0, 1.0), size=0.14
)
# Only reflect in glossy surfaces (eyes), don't flatten diffuse skin
catch.visible_diffuse = False

# ==============================================================================
# 3. CAMERA (85mm PORTRAIT, SHALLOW DoF)
# ==============================================================================
cam_data = bpy.data.cameras.new("Cover_Cam")
cam_data.lens = 85.0
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 1.65
cam_data.dof.aperture_fstop = 2.8
cam_obj = bpy.data.objects.new("Cover_Cam", cam_data)
scene.collection.objects.link(cam_obj)
cam_obj.location = (0.0, -1.65, 1.62)
cam_obj.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam_obj

# ==============================================================================
# 4. COVER-READY MATERIALS (SSS SKIN, ANISOTROPIC HAIR, CORNEA)
# ==============================================================================
def make_skin_mat(name="Cover_Skin_SSS"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.58, 0.36, 0.27, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42
    # Random Walk SSS for warm ears/nose/eyelids
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.35
        bsdf.inputs["Subsurface Scale"].default_value = 0.015
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    # Subtle peach-fuzz sheen
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.2
        bsdf.inputs["Sheen Roughness"].default_value = 0.65
    # Micro-bump breakup (noise placeholder; swap for pore normal map)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 280.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_hair_mat(name="Cover_Hair_Strand"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    hair = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    hair.inputs["Color"].default_value = (0.04, 0.025, 0.018, 1.0)
    hair.inputs["Roughness"].default_value = 0.28
    hair.inputs["Radial Roughness"].default_value = 0.35
    hair.inputs["Coat"].default_value = 0.25
    nt.links.new(hair.outputs["BSDF"], out.inputs["Surface"])
    return mat

def make_cornea_mat(name="Cover_Eye_Cornea"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.02
    bsdf.inputs["IOR"].default_value = 1.376
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 1.0
    return mat

make_skin_mat()
make_hair_mat()
make_cornea_mat()
print("Cover-art rig and materials created.")
