#!/usr/bin/env python3
"""
Build ORIGINAL articulated Harbor End skateboards (stiff + soft presets) in Blender 5.3.

Blender frame: +Y = nose (forward), +X = board right, +Z = up.
glTF export (Y-up): Godot -Z = nose/forward, +X = right, +Y = up.

Node tree (identical in both GLBs):
  BoardRoot                         (origin on ground under deck centre)
    DeckPivot                       (roll pivot at deck mid-plane centre; roll about local long axis)
      Deck                          (maple plies / grip top / bottom graphic)
      GripStripe_Nose, GripStripe_Tail
      Bolt_F_1..4, Bolt_R_1..4       (8 truck mounting bolts on the grip)
    FrontTruckBaseplate             (fixed to BoardRoot; rolls WITH the deck at runtime)
      FrontKingpin, FrontBushingBarrel, FrontBushingCone, ...
      FrontTruckHangerPivot         (kingpin-axis pivot; steers + counter-rolls to stay level)
        FrontHanger
        WheelFL, WheelFR            (spin about local X axle)
    RearTruckBaseplate
      ...
      RearTruckHangerPivot
        RearHanger
        WheelRL, WheelRR
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

ROOT = "/workspace/husky-skate-meshes"
TEX = os.path.join(ROOT, "textures")
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

L = 0.81
HALF_W = 0.1075
TH = 0.0115
DECK_BOT = 0.0910
PIVOT_Z = DECK_BOT + TH * 0.5
TRUCK_Y = 0.185
WHEEL_R = 0.027
WHEEL_W = 0.032
WHEEL_X = 0.100
RAKE_DEG = 30.0
KP_TOP_Z = 0.0810
KP_TOP_Y = 0.010

PRESETS = {
    "stiff": dict(
        graphic="deck_graphic_stiff.png",
        bushing=(0.42, 0.035, 0.045, 1.0), bushing_rough=0.42,
        bushing2=(0.07, 0.06, 0.07, 1.0),
        truck=(0.16, 0.17, 0.19, 1.0), truck_rough=0.38, truck_metal=0.85,
        wheel=(0.95, 0.93, 0.86, 1.0), wheel_rough=0.34, wheel_alpha=1.0,
        wheel_mark=(0.55, 0.08, 0.08, 1.0),
        nose_bolt=(0.95, 0.72, 0.22, 1.0), nose_bolt_metal=1.0,
        stripe=(0.92, 0.70, 0.22, 1.0),
        bearing=(0.75, 0.60, 0.22, 1.0),
    ),
    "soft": dict(
        graphic="deck_graphic_soft.png",
        bushing=(0.20, 0.78, 0.72, 1.0), bushing_rough=0.40,
        bushing2=(0.95, 0.62, 0.20, 1.0),
        truck=(0.80, 0.82, 0.85, 1.0), truck_rough=0.30, truck_metal=0.92,
        wheel=(0.98, 0.64, 0.22, 0.78), wheel_rough=0.22, wheel_alpha=0.78,
        wheel_mark=(0.20, 0.62, 0.60, 1.0),
        nose_bolt=(0.16, 0.72, 0.68, 1.0), nose_bolt_metal=0.6,
        stripe=(0.20, 0.78, 0.72, 1.0),
        bearing=(0.85, 0.86, 0.88, 1.0),
    ),
}


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, color, rough=0.6, metal=0.0, albedo=None, normal=None, nstr=0.8, alpha=1.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat > 0 and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
        try:
            m.blend_method = "BLEND"
        except Exception:
            pass
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    if albedo or normal:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        if albedo:
            t = nt.nodes.new("ShaderNodeTexImage")
            im = bpy.data.images.load(os.path.join(TEX, albedo), check_existing=True)
            im.pack()
            t.image = im
            nt.links.new(tc.outputs["UV"], t.inputs["Vector"])
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if normal:
            t = nt.nodes.new("ShaderNodeTexImage")
            im = bpy.data.images.load(os.path.join(TEX, normal), check_existing=True)
            im.colorspace_settings.name = "Non-Color"
            im.pack()
            t.image = im
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = nstr
            nt.links.new(tc.outputs["UV"], t.inputs["Vector"])
            nt.links.new(t.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.03
    bpy.context.collection.objects.link(e)
    e.location = Vector(loc)
    if parent is not None:
        bpy.context.view_layer.update()
        e.parent = parent
        e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e


def finish(obj, origin, parent, mats, smooth=True):
    me = obj.data
    o = Vector(origin)
    for v in me.vertices:
        v.co -= o
    obj.location = o
    for m in mats:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if parent is not None:
        bpy.context.view_layer.update()
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj


def box(name, center, size, origin, parent, m, bevel=0.0015):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    S = Matrix.Diagonal(Vector(size)).to_4x4()
    bmesh.ops.transform(bm, matrix=S, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES")
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return finish(ob, origin, parent, [m])


def cyl(name, center, radius, depth, axis, origin, parent, m, r2=None, segs=28, tilt_x=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=radius, radius2=radius if r2 is None else r2, depth=depth)
    if axis == "X":
        R = Euler((0, math.pi / 2, 0)).to_matrix()
    elif axis == "Y":
        R = Euler((math.pi / 2, 0, 0)).to_matrix()
    else:
        R = Matrix.Identity(3)
    if tilt_x:
        R = Matrix.Rotation(tilt_x, 3, "X") @ R
    bmesh.ops.transform(bm, matrix=R.to_4x4(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return finish(ob, origin, parent, [m])


def half_width(y):
    ay = abs(y)
    flat = 0.255
    if ay <= flat:
        return HALF_W
    t = min(1.0, (ay - flat) / (L / 2 - flat))
    return HALF_W * max(0.0, (1.0 - t ** 2.6)) ** 0.42


def kick(y):
    ay = abs(y)
    k0 = 0.27
    if ay <= k0:
        return 0.0
    t = (ay - k0) / (L / 2 - k0)
    amp = 0.050 if y > 0 else 0.044
    return amp * t ** 2.0


def concave(x, y):
    hw = max(half_width(y), 1e-4)
    u = min(1.0, abs(x) / hw)
    fade = 1.0 - min(1.0, max(0.0, (abs(y) - 0.30) / 0.10)) * 0.6
    return 0.0075 * u * u * fade


def build_deck(parent, m_grip, m_gfx, m_ply):
    NS, NW = 72, 18
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    ys = [-L / 2 + L * i / NS for i in range(NS + 1)]
    top, bot = [], []
    for y in ys:
        hw = half_width(y)
        rt, rb = [], []
        for j in range(NW + 1):
            x = -hw + 2 * hw * j / NW
            k = kick(y)
            c = concave(x, y)
            rt.append(bm.verts.new((x, y, DECK_BOT + TH + k + c)))
            rb.append(bm.verts.new((x, y, DECK_BOT + k + c)))
        top.append(rt)
        bot.append(rb)

    def uv_plan(v):
        return ((v.co.x / (2 * HALF_W)) + 0.5, (v.co.y / L) + 0.5)

    for i in range(NS):
        for j in range(NW):
            f = bm.faces.new((top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j]))
            f.material_index = 0
            for lp in f.loops:
                lp[uv].uv = uv_plan(lp.vert)
            f = bm.faces.new((bot[i][j], bot[i + 1][j], bot[i + 1][j + 1], bot[i][j + 1]))
            f.material_index = 1
            for lp in f.loops:
                uu, vv = uv_plan(lp.vert)
                lp[uv].uv = (1.0 - uu, vv)   # underside viewed from below: keep graphic readable
        for j, flip in ((0, False), (NW, True)):
            vs = (top[i][j], bot[i][j], bot[i + 1][j], top[i + 1][j])
            if flip:
                vs = tuple(reversed(vs))
            f = bm.faces.new(vs)
            f.material_index = 2
            for lp in f.loops:
                zz = (lp.vert.co.z - DECK_BOT - kick(lp.vert.co.y)) / TH
                lp[uv].uv = ((lp.vert.co.y / L) + 0.5, max(0.0, min(1.0, zz)) * 0.999)
    for i, flip in ((0, True), (NS, False)):
        for j in range(NW):
            vs = (top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j])
            if flip:
                vs = tuple(reversed(vs))
            try:
                f = bm.faces.new(vs)
                f.material_index = 2
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Deck")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Deck", me)
    bpy.context.collection.objects.link(ob)
    return finish(ob, (0, 0, PIVOT_Z), parent, [m_grip, m_gfx, m_ply], smooth=False)


def top_z(x, y):
    return DECK_BOT + TH + kick(y) + concave(x, y)


def build(preset):
    P = PRESETS[preset]
    clear_scene()
    m_grip = mat("GripTape", (0.06, 0.06, 0.07, 1), 0.95, albedo="grip_albedo.png", normal="grip_normal.png", nstr=0.9)
    m_gfx = mat("DeckGraphic_" + preset, (1, 1, 1, 1), 0.38, albedo=P["graphic"], coat=0.35)
    m_ply = mat("MaplePly", (0.76, 0.56, 0.34, 1), 0.55, albedo="ply_albedo.png")
    m_truck = mat("Truck_" + preset, P["truck"], P["truck_rough"], P["truck_metal"])
    m_bush = mat("BushingBoardside_" + preset, P["bushing"], P["bushing_rough"])
    m_bush2 = mat("BushingRoadside_" + preset, P["bushing2"], P["bushing_rough"])
    m_steel = mat("HardwareSteel", (0.72, 0.73, 0.75, 1), 0.28, 1.0)
    m_wheel = mat("Wheel_" + preset, P["wheel"], P["wheel_rough"], 0.0, alpha=P["wheel_alpha"], coat=0.4)
    m_mark = mat("WheelMark_" + preset, P["wheel_mark"], 0.4)
    m_bear = mat("Bearing_" + preset, P["bearing"], 0.3, 0.8)
    m_nose = mat("NoseBolt_" + preset, P["nose_bolt"], 0.25, P["nose_bolt_metal"])
    m_tailbolt = mat("TailBoltSteel", (0.55, 0.56, 0.58, 1), 0.35, 1.0)
    m_stripe = mat("GripStripe_" + preset, P["stripe"], 0.85)
    m_tailstripe = mat("GripStripeTail", (0.80, 0.80, 0.78, 1), 0.9)

    root = empty("BoardRoot", (0, 0, 0))
    deck_p = empty("DeckPivot", (0, 0, PIVOT_Z), root)
    build_deck(deck_p, m_grip, m_gfx, m_ply)

    for nm, yy, mm in (("GripStripe_Nose", 0.318, m_stripe), ("GripStripe_Tail", -0.318, m_tailstripe)):
        z = top_z(0, yy) + 0.0006
        box(nm, (0, yy, z), (0.15, 0.016, 0.0012), (0, 0, PIVOT_Z), deck_p, mm, bevel=0.0003)

    for tag, ty, mm in (("F", TRUCK_Y, m_nose), ("R", -TRUCK_Y, m_tailbolt)):
        n = 0
        for bx in (-0.0205, 0.0205):
            for by in (-0.0265, 0.0265):
                n += 1
                y = ty + by
                z = top_z(bx, y) + 0.0012
                cyl(f"Bolt_{tag}_{n}", (bx, y, z), 0.0052, 0.0026, "Z", (0, 0, PIVOT_Z), deck_p, mm, segs=16)

    rake = math.radians(RAKE_DEG)
    for tag, sgn in (("Front", 1.0), ("Rear", -1.0)):
        ty = sgn * TRUCK_Y
        base_o = (0.0, ty, DECK_BOT)
        base = empty(f"{tag}TruckBaseplate", base_o, root)
        box(f"{tag}Baseplate", (0, ty, DECK_BOT - 0.0045), (0.056, 0.078, 0.009), base_o, base, m_truck, bevel=0.002)
        cup_y = ty + sgn * 0.030
        cyl(f"{tag}PivotCup", (0, cup_y, DECK_BOT - 0.013), 0.0095, 0.014, "Z", base_o, base, m_truck, segs=18)
        # kingpin axis points down and toward board centre: dir = (0, -sgn*sin(rake), -cos(rake))
        kdir = Vector((0.0, -sgn * math.sin(rake), -math.cos(rake)))
        ktop = Vector((0.0, ty - sgn * KP_TOP_Y, KP_TOP_Z))
        kat = lambda t: ktop + kdir * t
        tilt = -sgn * rake
        cyl(f"{tag}Kingpin", kat(0.034), 0.0038, 0.070, "Z", base_o, base, m_steel, segs=14, tilt_x=tilt)
        cyl(f"{tag}BushingWasherTop", kat(0.0055), 0.0145, 0.0018, "Z", base_o, base, m_steel, segs=24, tilt_x=tilt)
        cyl(f"{tag}BushingBarrel", kat(0.0125), 0.0125, 0.012, "Z", base_o, base, m_bush, segs=24, tilt_x=tilt)
        piv = kat(0.026)
        hp = empty(f"{tag}TruckHangerPivot", piv, base)
        # orient hanger pivot so its local Y axis follows the kingpin axis (Godot: local Y = kingpin)
        hp.rotation_mode = "XYZ"
        hp.rotation_euler = (tilt, 0.0, 0.0)
        bpy.context.view_layer.update()
        hz = WHEEL_R + 0.009
        hang_y = ty - sgn * 0.004
        box(f"{tag}Hanger", (0, hang_y, hz), (0.118, 0.024, 0.026), piv, hp, m_truck, bevel=0.004)
        cyl(f"{tag}Axle", (0, hang_y, WHEEL_R), 0.0042, 0.232, "X", piv, hp, m_steel, segs=14)
        cyl(f"{tag}HangerPivotNose", (0, cup_y, DECK_BOT - 0.020), 0.007, 0.018, "Z", piv, hp, m_truck, segs=14)
        cyl(f"{tag}HangerKingpinBoss", kat(0.021), 0.0155, 0.012, "Z", piv, hp, m_truck, segs=20, tilt_x=tilt)
        # roadside cone: wide at top (toward hanger), narrow toward nut -> flip
        cyl(f"{tag}BushingCone", kat(0.0375), 0.0085, 0.011, "Z", base_o, base, m_bush2, r2=0.0135, segs=24, tilt_x=tilt)
        cyl(f"{tag}KingpinWasher", kat(0.0440), 0.0115, 0.0018, "Z", base_o, base, m_steel, segs=20, tilt_x=tilt)
        cyl(f"{tag}KingpinNut", kat(0.0485), 0.0062, 0.007, "Z", base_o, base, m_steel, segs=6, tilt_x=tilt)
        for side, sx in (("L", -1.0), ("R", 1.0)):
            wn = f"Wheel{tag[0]}{side}"
            wx = sx * WHEEL_X
            wc = (wx, hang_y, WHEEL_R)
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=36,
                                  radius1=WHEEL_R, radius2=WHEEL_R, depth=WHEEL_W)
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.004, segments=3, affect="EDGES")
            R = Euler((0, math.pi / 2, 0)).to_matrix().to_4x4()
            bmesh.ops.transform(bm, matrix=R, verts=bm.verts)
            bmesh.ops.translate(bm, vec=Vector(wc), verts=bm.verts)
            me = bpy.data.meshes.new(wn)
            bm.to_mesh(me)
            bm.free()
            wob = bpy.data.objects.new(wn, me)
            bpy.context.collection.objects.link(wob)
            finish(wob, wc, hp, [m_wheel])
            outer = wx + sx * (WHEEL_W / 2)
            cyl(f"{wn}_HubRing", (outer + sx * 0.0004, hang_y, WHEEL_R), 0.0165, 0.0012, "X", wc, wob, m_mark, segs=28)
            cyl(f"{wn}_Bearing", (outer + sx * 0.0012, hang_y, WHEEL_R), 0.0105, 0.0022, "X", wc, wob, m_bear, segs=24)
            cyl(f"{wn}_AxleNut", (outer + sx * 0.0030, hang_y, WHEEL_R), 0.0055, 0.0035, "X", wc, wob, m_steel, segs=6)
            cyl(f"{wn}_SpinDot", (outer + sx * 0.0006, hang_y, WHEEL_R + 0.0215), 0.0032, 0.0012, "X", wc, wob, m_mark, segs=12)
            inner = wx - sx * (WHEEL_W / 2)
            cyl(f"{wn}_Core", (inner - sx * 0.0004, hang_y, WHEEL_R), 0.0145, 0.0012, "X", wc, wob, m_mark, segs=24)

    bpy.context.view_layer.update()
    out = os.path.join(OUT, f"harbor_board_{preset}.glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True,
                              export_materials="EXPORT", export_apply=False)
    print("WROTE", out)


if __name__ == "__main__":
    for p in ("stiff", "soft"):
        build(p)
