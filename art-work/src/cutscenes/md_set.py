"""Moving-day test: the Cafe Row / Front St blockout, built from the same numbers as godot_slice/world_builder.gd
(laundromat x -6..6, stairs + landing at x 6..8.3, cafe x 10..20, thrift x 28, bus stop x -13, across-street shops z 13+).
Game coords in, Blender out (see md_common.g). Run inside Blender: from md_set import build_set.
"""
import bpy, math, random, os
from mathutils import Vector
from md_common import *

M = {}
def mats():
    """palette: storybook, warm. Route coral #FF3D6B on climbable things, gold #FFCC40 on ledge ends / hero trim."""
    M["stucco_cream"] = mat("stucco_cream", C("#EBD9B4"), 0.95, tex="white_stucco_02", tile=3.0, tint=C("#F2DDB0"))
    M["laundry"] = mat("laundry", C("#61C7D6"), 0.9, tex="white_stucco_02", tile=3.0, tint=C("#6DCBD9"))
    M["apt"] = mat("apt", C("#F7D9A0"), 0.95, tex="white_stucco_02", tile=3.0, tint=C("#F8DCA4"))
    M["cafe"] = mat("cafe", C("#F08470"), 0.9, tex="white_stucco_02", tile=3.0, tint=C("#F28C78"))
    M["thrift"] = mat("thrift", C("#E384B4"), 0.9, tex="white_stucco_02", tile=3.0, tint=C("#E88CB8"))
    M["bikefix"] = mat("bikefix", C("#9CC0EE"), 0.9, tex="white_stucco_02", tile=3.0, tint=C("#A3C6F0"))
    M["arcade"] = mat("arcade", C("#8C74E6"), 0.9, tex="white_stucco_02", tile=3.0, tint=C("#9078EA"))
    M["noodle"] = mat("noodle", C("#F2A65A"), 0.9, tex="white_stucco_02", tile=3.0, tint=C("#F4AB62"))
    M["copy"] = mat("copy", C("#5CB8A6"), 0.9, tex="white_stucco_02", tile=3.0, tint=C("#62BEAC"))
    M["brick"] = mat("brick", C("#B8664C"), 0.95, tex="red_brick_03", tile=3.0, tint=C("#E8B8A4"))
    M["trim"] = mat("trim", C("#473873"), 0.7)
    M["trim_light"] = mat("trim_light", C("#F5EEDD"), 0.8)
    M["road"] = mat("road", C("#6C6678"), 0.95, tex="asphalt_02", tile=4.0, tint=C("#B8AEC4"))
    M["walk"] = mat("walk", C("#D2C8D8"), 0.95, tex="concrete_pavement", tile=3.0, tint=C("#EAE0EC"))
    M["curb"] = mat("curb", C("#E4DCE4"), 0.9)
    M["white"] = mat("white", C("#F6F4EC"), 0.8)
    M["yellow"] = mat("yellow", C("#F2C040"), 0.8)
    M["gold"] = mat("gold", C("#FFCC40"), 0.45, emit=C("#FFCC40"), emit_strength=0.25)
    M["coral"] = mat("coral", C("#FF3D6B"), 0.4, emit=C("#FF3D6B"), emit_strength=0.2)
    M["door_gold"] = mat("door_gold", C("#FFCC40"), 0.5, emit=C("#FFB830"), emit_strength=0.3)
    M["glass"] = mat("glass", C("#2C4A66"), 0.08, spec=1.0)
    M["glass_warm"] = mat("glass_warm", C("#FFB060"), 0.3, emit=C("#FFA45A"), emit_strength=1.3)
    M["frame"] = mat("frame", C("#3A2E52"), 0.6)
    M["awn_aqua"] = mat("awn_aqua", C("#74D6E4"), 0.7)
    M["awn_y"] = mat("awn_y", C("#FFD34A"), 0.7)
    M["awn_w"] = mat("awn_w", C("#FFFFFF"), 0.7)
    M["metal"] = mat("metal", C("#8A8E9C"), 0.45, metal=0.6)
    M["dark"] = mat("dark", C("#2A2436"), 0.7)
    M["wood"] = mat("wood", C("#9A6B44"), 0.8)
    M["tank"] = mat("tank", C("#B98A5C"), 0.8)
    M["leaf1"] = mat("leaf1", C("#6BB04A"), 0.9); M["leaf2"] = mat("leaf2", C("#86C257"), 0.9); M["leaf3"] = mat("leaf3", C("#4F9A52"), 0.9)
    M["bark"] = mat("bark", C("#6E4A34"), 0.9)
    M["bus_y"] = mat("bus_y", C("#FBD233"), 0.45)
    M["bus_win"] = mat("bus_win", C("#6CC6F0"), 0.1, emit=C("#6CC6F0"), emit_strength=0.5)
    M["tire"] = mat("tire", C("#1F1B26"), 0.8)
    M["pink"] = mat("pink", C("#FF5AA6"), 0.5, emit=C("#FF5AA6"), emit_strength=1.0)
    M["couch"] = mat("couch", C("#5C9E38"), 0.95, tex=TEX + "/couch_fabric.png", tile=0.75, tint=(1, 1, 1))
    M["couch_dk"] = mat("couch_dk", C("#487E2C"), 0.95, tex=TEX + "/couch_fabric.png", tile=0.75, tint=(0.75, 0.75, 0.75))
    M["couch_leg"] = mat("couch_leg", C("#4A2E20"), 0.6)
    M["stamp"] = mat("stamp", (1, 1, 1), 0.9, alpha_tex="couch_stamp")
    M["grass"] = mat("grass", C("#79B35A"), 1.0)
    M["foam"] = mat("foam", C("#F4EBD8"), 0.9)
    for k in ("brick", "cream", "blue", "pink"):
        M["grid_" + k] = mat("grid_" + k, (1, 1, 1), 0.95, image=f"{TEX}/grid_{k}.png")
    for k in ("laundry", "cafe", "cafe_sub", "thrift", "bikefix", "arcade", "noodle", "copy", "busstop", "transit", "busfront", "bussign", "door3a",
              "uni", "uni_sticker", "free", "quest", "welcome", "counter0", "timetable", "basket_tag", "clipboard"):
        M["s_" + k] = mat("s_" + k, (1, 1, 1), 0.9, alpha_tex=k, emit_strength=1.0)
    for k in ("laundromat", "cafe", "arcade", "noodle"):
        M["i_" + k] = mat("i_" + k, (1, 1, 1), 1.0, image=f"{INT}interior_{k}_1024x512.png", emit=(1, 1, 1), emit_strength=0.9)

def sg(name, center, w, h, key, facing="z+", strength=None):
    """sign: picture plane, emission (neon-ish). strength lets the light-swap boost it."""
    q = quad(name, center, w, h, M["s_" + key], facing)
    return q

def front(name, x0, x1, ztop, depth, h, wallkey, fs=1, bevel=0.0):
    """building volume. ztop = z of the front plane. fs=+1: front faces +z (north-side shops), -1: faces -z (south side)."""
    cx = (x0 + x1) / 2; cz = ztop - fs * depth / 2
    b = box(name, (cx, h / 2, cz), (x1 - x0, h, depth), M[wallkey])
    # cornice + parapet
    box(name + "_cornice", (cx, h + 0.12, ztop - fs * (depth / 2 - 0.1)), (x1 - x0 + 0.5, 0.25, depth + 0.3), M["trim_light"])
    box(name + "_parapet", (cx, h + 0.45, ztop - fs * 0.15), (x1 - x0 + 0.2, 0.5, 0.3), M[wallkey])
    # plinth
    box(name + "_plinth", (cx, 0.2, ztop + fs * 0.05), (x1 - x0 + 0.1, 0.4, 0.16), M["trim"])
    return b

def window(name, cx, cy, w, h, zf, fs, card=None, warm=False, frame=True):
    e = 0.04
    if frame: box(name + "_fr", (cx, cy, zf + fs * 0.05), (w + 0.28, h + 0.28, 0.12), M["frame"])
    face = "z+" if fs > 0 else "z-"
    if card: quad(name + "_card", (cx, cy, zf + fs * 0.115), w, h, M["i_" + card], face)
    elif warm: quad(name + "_w", (cx, cy, zf + fs * 0.115), w, h, M["glass_warm"], face)
    else: box(name + "_g", (cx, cy, zf + fs * 0.1), (w, h, 0.05), M["glass"])
    box(name + "_sill", (cx, cy - h / 2 - 0.1, zf + fs * 0.14), (w + 0.4, 0.1, 0.3), M["trim_light"])

def awning(name, cx, w, y, zf, fs, depth=1.8, stripes=True, m1="awn_y", m2="awn_w"):
    n = max(2, int(w / 0.85)); sw = w / n
    for i in range(n):
        m = M[m1] if i % 2 == 0 or not stripes else M[m2]
        box(f"{name}_{i}", (cx - w / 2 + sw * (i + 0.5), y, zf + fs * depth / 2), (sw + 0.005, 0.12, depth), m, rot=(15 * fs, 0, 0))
    box(name + "_valance", (cx, y - 0.3, zf + fs * (depth * 0.96 + 0.0)), (w, 0.25, 0.1), M[m1])

def tree(name, p, s=1.0, seed=0):
    rnd = random.Random(seed)
    x, y, z = p
    cyl(name + "_t", (x, y + 1.0 * s, z), 0.14 * s, 2.0 * s, M["bark"], "y", 10)
    for i in range(4):
        r = (1.0 + rnd.random() * 0.4) * s
        ox, oy, oz = rnd.uniform(-0.8, 0.8) * s, rnd.uniform(2.3, 3.4) * s, rnd.uniform(-0.8, 0.8) * s
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=g(x + ox, y + oy, z + oz))
        o = bpy.context.active_object; o.name = f"{name}_l{i}"; o.data.materials.append(M[["leaf1", "leaf2", "leaf3"][i % 3]])
        for pp in o.data.polygons: pp.use_smooth = True
        o.scale = (1, 1, 0.82)
    bpy.ops.object.shade_smooth()

def lamp(name, x, z, h=4.6, glow=True):
    cyl(name + "_pole", (x, h / 2, z), 0.07, h, M["frame"], "y", 8)
    box(name + "_arm", (x, h, z + 0.55), (0.08, 0.08, 1.1), M["frame"])
    box(name + "_head", (x, h - 0.1, z + 1.05), (0.4, 0.16, 0.22), M["frame"])
    box(name + "_bulb", (x, h - 0.22, z + 1.05), (0.28, 0.06, 0.14), M["glass_warm"])

def utility_pole(name, x, z, h=8.0):
    cyl(name, (x, h / 2, z), 0.14, h, M["wood"], "y", 8)
    box(name + "_x", (x, h - 0.5, z), (0.1, 0.12, 2.6), M["wood"])
    box(name + "_x2", (x, h - 1.4, z), (0.1, 0.12, 2.0), M["wood"])

def wire(name, p0, p1, sag=0.5, r=0.012, n=14):
    pts = []
    for i in range(n + 1):
        t = i / n; p = Vector(p0).lerp(Vector(p1), t); p.y -= sag * 4 * t * (1 - t); pts.append(p)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 1
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        gp = g(p); sp.points[i].co = (gp.x, gp.y, gp.z, 1)
    o = bpy.data.objects.new(name, cu); cu.materials.append(M["dark"]); bpy.context.scene.collection.objects.link(o)

def couch(name, loc_g, rot_deg=(0, 0, 0), idx=20):
    """The ugly green couch, 2.4 x 0.95 x 0.95 m. Origin: bottom centre. Returns a parent Empty (Blender object)."""
    par = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(par)
    parts = []
    def P(n, c, s, m, bev=0.05):
        o = box(f"{name}_{n}", (0, 0, 0), s, m, idx=idx, bevel=bev)
        o.location = Vector((c[0], -c[2], c[1])); o.parent = par; parts.append(o)
        for p in o.data.polygons: p.use_smooth = True
        return o
    P("base", (0, 0.28, 0), (2.4, 0.34, 0.95), M["couch_dk"], 0.06)
    P("back", (0, 0.72, -0.37), (2.4, 0.74, 0.28), M["couch_dk"], 0.09)
    P("armL", (-1.12, 0.52, 0), (0.24, 0.62, 0.95), M["couch"], 0.09)
    P("armR", (1.12, 0.52, 0), (0.24, 0.62, 0.95), M["couch"], 0.09)
    for i, x in enumerate((-0.66, 0.0, 0.66)):
        P(f"cush{i}", (x, 0.52, 0.1), (0.64, 0.17, 0.66), M["couch"], 0.07)
    for i, x in enumerate((-0.62, 0.0, 0.62)):
        P(f"bcush{i}", (x, 0.78, -0.2), (0.62, 0.52, 0.2), M["couch"], 0.08)
    for dx in (-1.05, 1.05):
        for dz in (-0.38, 0.38):
            o = cyl(f"{name}_leg", (0, 0, 0), 0.05, 0.12, M["couch_leg"], "y", 8, idx=idx)
            o.location = Vector((dx, -dz, 0.06)); o.parent = par
    st = quad(f"{name}_stamp", (0, 0, 0), 0.58, 0.15, M["stamp"], "z+", idx=idx)
    st.location = Vector((0, 0.089, 0.86)); st.parent = par      # on the centre back cushion, faces the seat (game +z)
    par.location = g(loc_g)
    par.rotation_euler = (math.radians(rot_deg[0]), math.radians(-rot_deg[2]), math.radians(rot_deg[1]))
    return par

def bus(name, loc_g, rot_y=0.0):
    par = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(par)
    def P(n, c, s, m, bev=0.12):
        o = box(f"{name}_{n}", (0, 0, 0), s, m, bevel=bev); o.location = Vector((c[0], -c[2], c[1])); o.parent = par
        return o
    P("lower", (0, 0.975, 0), (9.0, 1.35, 2.5), M["bus_y"], 0.1)
    P("glass", (0, 2.0, 0), (9.02, 0.75, 2.52), M["bus_win"], 0.04)
    P("roof", (0, 2.65, 0), (9.0, 0.5, 2.5), M["bus_y"], 0.15)
    P("stripe", (0, 0.9, 0), (9.04, 0.12, 2.54), M["pink"], 0.01)
    P("skirt", (0, 0.45, 0), (8.6, 0.3, 2.3), M["dark"], 0.02)
    for sx in (-3.0, 3.0):
        for sz in (-1.2, 1.2):
            w = cyl(f"{name}_wheel", (0, 0, 0), 0.5, 0.32, M["tire"], "z", 18); w.location = Vector((sx, -sz, 0.5)); w.parent = par
    # door (on the sidewalk side = -z game), front sign
    P("door", (-2.4, 1.15, -1.27), (1.0, 1.9, 0.06), M["bus_win"], 0.01)
    f = quad(name + "_fsign", (0, 0, 0), 2.0, 0.32, M["s_busfront"], "x+"); f.location = Vector((4.52, 0, 2.55)); f.parent = par
    s = quad(name + "_sside", (0, 0, 0), 4.0, 0.34, M["s_bussign"], "z+"); s.location = Vector((0.5, 1.27, 2.85)); s.parent = par
    s2 = quad(name + "_sside2", (0, 0, 0), 4.0, 0.34, M["s_bussign"], "z-"); s2.location = Vector((0.5, -1.27, 2.85)); s2.parent = par
    par.location = g(loc_g); par.rotation_euler = (0, 0, math.radians(rot_y))
    return par

def build_set(bus_at=-13.0, with_bus=True, with_street_couch=True, extras=True, back_row=True):
    mats()
    # ---------------------------------------------------------- ground
    Z0, Z1 = 0.5, 11.5                                     # road (game z)
    box("road", (0, -0.1, (Z0 + Z1) / 2), (260, 0.2, Z1 - Z0), M["road"])
    box("walk_n", (0, -0.05, (-14 + Z0) / 2), (260, 0.3, 14.5), M["walk"])
    box("walk_s", (0, -0.05, (Z1 + 21) / 2), (260, 0.3, 21 - Z1), M["walk"])
    box("curb_n", (0, 0.07, Z0 - 0.1), (260, 0.2, 0.22), M["curb"])
    box("curb_s", (0, 0.07, Z1 + 0.1), (260, 0.2, 0.22), M["curb"])
    # a gold curb end where the sidewalk meets the bus lane (route accent: ledge ends are gold)
    for x in (-18.0, 4.5):
        box(f"curbgold_{x}", (x, 0.2, Z0 - 0.1), (0.9, 0.12, 0.3), M["gold"])
    box("grass_back", (0, -0.4, -60), (400, 0.2, 100), M["walk"])
    # back row (the next street north): plain windowed blocks so no empty lot shows behind the laundromat / tower
    if back_row:
        xs = list(range(-70, 90, 13))
        for i, x0 in enumerate(xs):
            hh = (9, 12, 8, 14, 10, 11, 7.5, 13)[i % 8]; gk = ("grid_cream", "grid_brick", "grid_pink", "grid_blue")[i % 4]
            o = box(f"bk{i}", (x0 + 6.5, hh / 2, -24 - (i % 3) * 1.5), (12.6, hh, 8), M[gk])
            box(f"bk{i}_cor", (x0 + 6.5, hh + 0.12, -24 - (i % 3) * 1.5), (13.0, 0.25, 8.3), M["trim_light"])
            for p in o.data.uv_layers.active.data: p.uv = (p.uv[0] * 12.6 / 6.0, p.uv[1] * hh / 3.2)
    # road paint: double yellow centre, dashed white, zebra crossing at x -5
    for dz in (-0.12, 0.12): box(f"cl{dz}", (0, 0.003, 6.0 + dz), (260, 0.01, 0.1), M["yellow"])
    for x in range(-60, 70, 6): box(f"dash_n{x}", (x, 0.003, 3.1), (2.4, 0.01, 0.1), M["white"]); box(f"dash_s{x}", (x, 0.003, 8.9), (2.4, 0.01, 0.1), M["white"])
    for i in range(9): box(f"zebra{i}", (-6.5 + i * 0.7, 0.004, 6.0), (0.4, 0.01, 10.2), M["white"])
    # ---------------------------------------------------------- north side (z < 0 fronts at z=-4)
    ZF = -4.0
    # laundromat ground floor (teal) with the real storefront opening, apartment above
    front("laundry_gf", -6, 6, ZF, 10, 3.2, "laundry", 1)
    box("laundry_apt", (0, 3.2 + 1.8, -9), (12.2, 3.6, 10.2), M["apt"])           # upper floor, warm walls
    box("laundry_slab", (0, 3.35, -8.9), (12.6, 0.3, 10.5), M["trim"])
    box("laundry_apt_cornice", (0, 6.9, -8.9), (12.8, 0.25, 10.6), M["trim_light"])
    box("laundry_apt_parapet", (0, 7.3, -4.2), (12.4, 0.55, 0.3), M["apt"])
    # storefront: big window with the laundromat card, door at the left
    window("laundry_win", 1.4, 1.6, 5.4, 1.9, ZF, 1, card="laundromat")
    box("laundry_door", (-3.9, 1.1, ZF + 0.07), (1.1, 2.2, 0.1), M["frame"]); quad("laundry_door_g", (-3.9, 1.1, ZF + 0.14), 0.8, 1.9, M["glass_warm"], "z+")
    box("laundry_header", (0, 3.0, ZF + 0.12), (11.6, 0.8, 0.2), M["trim"])
    sg("sign_laundry", (0, 2.98, ZF + 0.25), 6.6, 0.72, "laundry")
    box("laundry_neonline", (0, 2.52, ZF + 0.22), (7.8, 0.08, 0.08), M["pink"])
    awning("laundry_awn", 0, 7.8, 3.05, ZF, 1, depth=1.4, stripes=False, m1="awn_aqua")
    for x in (-3.9, 3.9): box(f"awn_end_{x}", (x, 3.1, ZF + 1.4), (0.35, 0.14, 0.35), M["gold"])      # gold ledge ends on the awning
    # upper windows: three lit warm
    for i, x in enumerate((-3.8, 0, 3.8)):
        window(f"apt_win{i}", x, 5.1, 1.7, 1.5, ZF, 1, warm=(i != 1))
    # flower box + laundry hanging from the apartment (small gag)
    box("flowerbox", (-3.8, 4.15, ZF + 0.35), (1.9, 0.3, 0.4), M["wood"])
    for i in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.17, location=g(-4.5 + i * 0.3, 4.42, ZF + 0.35))
        bpy.context.active_object.data.materials.append(M["leaf2" if i % 2 else "coral"])
    # roof: water tower (Fable-style gag on a tiny laundromat) + AC + vent
    for lx in (-1.9, 1.9):
        for lz in (-7.6, -5.6): cyl(f"wt_leg{lx}{lz}", (lx, 8.6, lz), 0.07, 3.0, M["frame"], "y", 8)
    cyl("wt_tank", (0, 10.6, -6.6), 2.1, 2.2, M["tank"], "y", 28)
    cyl("wt_roof", (0, 11.95, -6.6), 2.2, 0.7, M["tank"], "y", 28, r2=0.05)
    for yy in (10.0, 10.9): cyl(f"wt_band{yy}", (0, yy, -6.6), 2.14, 0.1, M["frame"], "y", 28)
    box("wt_label", (0, 10.55, -4.5), (2.4, 0.9, 0.04), M["white"])
    box("ac1", (4.2, 7.9, -9), (1.4, 1.0, 1.4), M["metal"]); box("ac2", (-4.4, 7.8, -11), (1.2, 0.8, 1.0), M["metal"])
    # stairs + landing + tower (the real route)
    N = 14; z0, z1 = -2.0, -10.0
    for i in range(N):
        zc = z0 + (z1 - z0) * (i + 0.5) / N; top = 3.5 * (i + 1) / N
        box(f"step{i}", (7.2, top / 2, zc), (2.1, top, abs(z1 - z0) / N + 0.02), M["walk"])
        box(f"nose{i}", (7.2, top + 0.015, zc + 0.5 * abs(z1 - z0) / N - 0.07), (2.12, 0.04, 0.16), M["gold"])
    box("landing", (7.2, 3.4, -12.0), (2.2, 0.2, 4.0), M["walk"])
    box("landing_fill", (7.2, 1.64, -12.0), (2.16, 3.28, 3.96), M["walk"])   # inset: coplanar faces with the slab made a solid ink seam
    # coral rail: posts + sloped top bar + landing rail
    ang = math.degrees(math.atan2(3.5, 8.0)); hyp = math.hypot(3.5, 8.0)
    box("rail_slope", (8.25, 3.5 / 2 + 1.0, -6.0), (0.1, 0.1, hyp), M["coral"], rot=(ang, 0, 0))
    box("rail_slope_low", (8.25, 3.5 / 2 + 0.5, -6.0), (0.06, 0.06, hyp), M["coral"], rot=(ang, 0, 0))
    for i in range(0, N + 1, 2):
        zc = z0 + (z1 - z0) * i / N; top = 3.5 * i / N
        box(f"post{i}", (8.25, top + 0.5, zc), (0.07, 1.0, 0.07), M["coral"])
    box("rail_land", (8.25, 4.5, -12.0), (0.1, 0.1, 4.0), M["coral"]); box("rail_land_low", (8.25, 4.0, -12.0), (0.06, 0.06, 4.0), M["coral"])
    for zc in (-10.0, -11.0, -12.0, -13.0, -14.0): box(f"lpost{zc}", (8.25, 4.0, zc), (0.07, 1.0, 0.07), M["coral"])
    box("rail_gold_end", (8.25, 4.55, -14.05), (0.22, 0.14, 0.22), M["gold"])
    # stair-tower: 3A, gold door in a coral frame; plus Jules's apartment door on the laundromat wall (x=6)
    box("tower", (8.0, 6.2, -16.0), (4.2, 5.4, 4.0), M["apt"])
    box("tower_cornice", (8.0, 8.97, -16.0), (4.5, 0.25, 4.3), M["trim_light"])
    box("door3a_frame", (7.2, 3.5 + 1.2, -14.0 + 0.08), (1.6, 2.4, 0.15), M["coral"])
    box("door3a", (7.2, 3.5 + 1.05, -14.0 + 0.17), (1.1, 2.1, 0.06), M["door_gold"])
    sg("sign3a", (7.2, 3.5 + 2.7, -14.0 + 0.1), 0.9, 0.28, "door3a")
    box("aptdoor_frame", (6.08, 3.5 + 1.1, -11.7), (0.14, 2.3, 1.4), M["frame"])
    box("aptdoor", (6.16, 3.5 + 1.05, -11.7), (0.08, 2.1, 1.1), M["laundry"])
    box("aptdoor_knob", (6.24, 3.5 + 1.0, -11.35), (0.08, 0.1, 0.1), M["gold"])
    # welcome mat on the landing
    box("doormat", (7.2, 3.52, -13.4), (1.1, 0.04, 0.7), M["coral"])
    # ---- cafe
    front("cafe_b", 10, 20, ZF, 8, 3.6, "cafe", 1)
    window("cafe_win1", 11.9, 1.6, 2.4, 1.6, ZF, 1, card="cafe"); window("cafe_win2", 18.1, 1.6, 2.4, 1.6, ZF, 1, card="cafe")
    box("cafe_door", (15, 1.1, ZF + 0.07), (1.3, 2.2, 0.1), M["frame"]); quad("cafe_door_g", (15, 1.1, ZF + 0.14), 1.0, 1.9, M["glass_warm"], "z+")
    awning("cafe_awn", 15, 10.2, 2.95, ZF, 1, depth=1.8)
    sg("sign_cafe", (15, 4.55, ZF + 0.2), 5.2, 0.98, "cafe")
    sg("sign_cafe_sub", (15, 4.0, ZF + 0.2), 5.0, 0.38, "cafe_sub")
    # quest board next to the door (Fable joke from ART_DIRECTION §6)
    box("quest_post", (12.9, 1.0, ZF + 0.5), (0.9, 1.2, 0.08), M["wood"]); sg("quest", (12.9, 1.0, ZF + 0.56), 0.78, 0.55, "quest")
    box("dumpster", (21.3, 0.7, -5.0), (1.8, 1.4, 1.2), mat("dump", C("#40A068"), 0.7))
    box("sandwich_board", (16.8, 0.5, -1.4), (0.7, 1.0, 0.06), M["dark"], rot=(0, 0, 0))
    # ---- thrift (further east)
    front("thrift_b", 24.5, 31.5, -3.0, 10, 5.0, "thrift", 1)
    window("thrift_win", 28, 1.7, 4.6, 1.7, -3.0, 1, warm=True)
    sg("sign_thrift", (28, 3.9, -2.85), 3.4, 1.05, "thrift")
    box("thrift_rack", (27.0, 0.8, -1.8), (1.6, 1.6, 0.3), M["metal"])
    # ---- bike fix (west)
    front("bike_b", -27.5, -20.5, -3.0, 10, 4.0, "bikefix", 1)
    window("bike_win", -24, 1.6, 4.6, 1.6, -3.0, 1, warm=True)
    sg("sign_bike", (-24, 3.3, -2.85), 3.0, 0.86, "bikefix")
    # ---- filler buildings north (west and east), plain but windowed
    fill_n = [(-60, -50, 7, "grid_brick", 5), (-50, -39, 6, "grid_cream", 8), (-39, -27.5, 8, "grid_blue", 9), (-20.5, -16.5, 5.5, "grid_pink", 4),
              (32, 41, 7.5, "grid_brick", 7), (41, 52, 5.5, "grid_cream", 6), (52, 66, 9, "grid_blue", 8), (66, 80, 6.5, "grid_pink", 6)]
    for i, (a, b, hh, gk, d) in enumerate(fill_n):
        zf = -3.0 + (0.4 if i % 2 else 0)
        o = box(f"fn{i}", ((a + b) / 2, hh / 2, zf - 6), (b - a, hh, 12), M[gk])
        # the grid image maps once per face: set UV scale via mapping repeat
        box(f"fn{i}_cor", ((a + b) / 2, hh + 0.12, zf - 5.9), (b - a + 0.5, 0.25, 12.2), M["trim_light"])
        for p in o.data.uv_layers.active.data: p.uv = (p.uv[0] * (b - a) / 6.0, p.uv[1] * hh / 3.2)
    # ---------------------------------------------------------- south side (fronts at z=13 facing -z)
    SZ = 13.0
    south = [(-20, -12, 6, "arcade", "arcade", "arcade"), (-9.5, -2.5, 4.5, "noodle", "noodle", "noodle"), (13.5, 22.5, 7, "copy", None, "copy")]
    for i, (a, b, hh, wk, card, sk) in enumerate(south):
        front(f"south{i}", a, b, SZ, 8, hh, wk, -1)
        cx = (a + b) / 2
        if card: window(f"south{i}_win", cx, 1.7, (b - a) - 1.6, 1.8, SZ, -1, card=card)
        else: window(f"south{i}_win", cx, 1.7, (b - a) - 1.6, 1.8, SZ, -1, warm=True)
        sg(f"south{i}_sign", (cx, hh - 1.0, SZ - 0.25), (b - a) * 0.75, 0.95, sk, "z-")
        # upper windows
        if hh > 5:
            for k in range(2): window(f"south{i}_uw{k}", cx - 1.6 + k * 3.2, hh - 2.6 if hh > 6 else 3.9, 1.5, 1.3, SZ, -1, warm=(k == 0))
    # the polished university sign that everyone ignores (low wall at z ~12)
    box("uni_wall", (4, 0.6, 12.3), (7, 1.2, 0.6), M["trim"])
    quad("uni_sign", (4, 0.62, 12.3 - 0.31), 6.6, 1.1, M["s_uni"], "z-")
    st = quad("uni_sticker", (6.4, 1.35, 12.3 - 0.32), 1.2, 0.45, M["s_uni_sticker"], "z-"); st.rotation_euler[1] = math.radians(8)
    fill_s = [(-45, -33, 7, "grid_cream", 3), (-33, -20.5, 9, "grid_pink", 5), (24, 36, 6, "grid_blue", 5), (36, 49, 8, "grid_brick", 6), (49, 65, 6, "grid_cream", 5)]
    for i, (a, b, hh, gk, d) in enumerate(fill_s):
        o = box(f"fs{i}", ((a + b) / 2, hh / 2, SZ + 6), (b - a, hh, 12), M[gk])
        box(f"fs{i}_cor", ((a + b) / 2, hh + 0.12, SZ + 5.9), (b - a + 0.5, 0.25, 12.2), M["trim_light"])
        for p in o.data.uv_layers.active.data: p.uv = (p.uv[0] * (b - a) / 6.0, p.uv[1] * hh / 3.2)
    # ---------------------------------------------------------- bus stop
    bx = -13.0; bz = -2.2
    box("bs_back", (bx, 1.3, bz - 0.9), (3.6, 2.4, 0.08), mat("bsglass", C("#7FE8F6"), 0.1, spec=1.0))
    box("bs_side", (bx - 1.8, 1.3, bz - 0.1), (0.08, 2.4, 1.6), M["glass"])
    box("bs_roof", (bx, 2.55, bz - 0.1), (3.9, 0.12, 2.0), M["trim"]); box("bs_roofline", (bx, 2.48, bz + 0.9), (3.9, 0.06, 0.06), M["pink"])
    box("bs_bench", (bx, 0.5, bz - 0.55), (2.8, 0.1, 0.5), M["yellow"])
    cyl("bs_pole", (bx + 2.4, 1.6, bz + 0.8), 0.06, 3.2, M["frame"], "y", 8)
    sg("bs_sign", (bx + 2.4, 3.0, bz + 0.86), 1.2, 0.75, "busstop"); sg("bs_transit", (bx, 2.8, bz + 0.97), 3.2, 0.4, "transit")
    # ---------------------------------------------------------- street props
    if extras:
        for i, x in enumerate((-36, -22, -6, 9, 22, 38, 52, 66)): lamp(f"lamp{i}", x, -0.9)
        for i, x in enumerate((-28, 16, 40)): lamp(f"lampS{i}", x + 6, 12.6, 4.6)
        for i, (x, z, s) in enumerate([(-17.5, -1.4, 1.0), (-3.5, -1.2, 0.95), (26.0, -1.2, 1.05), (44, -1.2, 1.0), (-31, -1.2, 1.1), (0, 12.2, 0.9), (-34, 12.2, 1.0), (52, 12.2, 1.0), (58, 12.2, 1.0)]):
            tree(f"tree{i}", (x, 0.0, z), s, i)
        for i, x in enumerate((-42, 62)): utility_pole(f"pole{i}", x, -0.9, 8.5 + (i % 2))
        wire("wire_a", (-42, 8.0, -0.9), (62, 8.2, -0.9), 3.0); wire("wire_b", (-42, 7.3, -0.9), (62, 7.5, -0.9), 2.6)
        # laundry carts + bike rack + bin + hydrant
        box("cart", (-2.5, 0.5, -3.2), (0.8, 0.6, 0.6), M["metal"]); box("cart2", (-3.5, 0.5, -3.1), (0.8, 0.6, 0.6), M["laundry"])
        for i in range(5): box(f"rack{i}", (-8.2 + i * 0.35, 0.45, -1.4), (0.04, 0.9, 0.5), M["metal"])
        box("bin", (6.0, 0.5, 0.1), (0.6, 1.0, 0.6), M["dark"]); cyl("hydrant", (-9.8, 0.4, 0.0), 0.16, 0.8, mat("hyd", C("#E04A3A"), 0.5), "y", 12)
        # bench and planter on the sidewalk by the stairs (the route's ledge)
        box("bench", (3.5, 0.45, -0.9), (2.2, 0.08, 0.5), M["wood"]); box("bench_l1", (2.6, 0.2, -0.9), (0.08, 0.4, 0.45), M["dark"]); box("bench_l2", (4.4, 0.2, -0.9), (0.08, 0.4, 0.45), M["dark"])
        # a few traffic-cone-wearing statue gag: knight on a plinth far down the street (Mill Square hint)
        box("plinth_knight", (-55, 0.6, 12.0), (1.4, 1.2, 1.4), M["trim_light"])
    if with_bus:
        bus("bus", (bus_at, 0.0, 2.6))
    if with_street_couch:
        couch("couch_street", (3.0, 0.0, -1.4), (0, 8, 0))
        # handmade FREE sign leaning on the couch
        q = quad("free_sign", (0, 0, 0), 0.62, 0.44, M["s_free"], "z+"); q.location = g(3.0, 0.62, -0.78); q.rotation_euler = (math.radians(-70), 0, math.radians(0)); q.pass_index = 20
    return M
