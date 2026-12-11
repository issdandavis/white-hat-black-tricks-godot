"""Harbor End props + the two job buildings with walk-in interiors (Graphy 2, Dec 11 2026; all ours).
  /workspace/gamedev/bin/blender -b -P harbor_props_build.py -- [ids...]
Reuses props_build.py helpers (MB/TMB, box, tube, export...). Conventions as props_build: metres, origin bottom-centre,
front = Blender -Y (Godot +Z). Exceptions noted per prop (pier deck + ferry use deck-top / waterline origins).
Textures: Poly Haven CC0 (weathered_planks), ours (textures/town, textures/district, textures/harbor)."""
import os, sys, math, random
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "props_build.py")).read().split("\nBUILD = {")[0]
exec(compile(_src, "props_build.py", "exec"))
HT = os.path.join(KIT, "textures", "harbor")
def htex(n): return dict(diff=os.path.join(HT, n + ".png"))
def bx(mb, x0, x1, y0, y1, z0, z1, mat, uv=1.0, skip_bottom=False):
    box(mb, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, uv_scale=uv, skip_bottom=skip_bottom)
def cbox(name, x0, x1, y0, y1, z0, z1): return collider_box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))
def hmats():
    m = tmats()
    m.update(planks=mat_pbr("pier_planks_weathered", **ph("weathered_planks"), color=(1, 1, 1), roughness=0.85),
             cedar=mat_pbr("weathered_cedar", **dtex("weathered_cedar"), color=(1, 1, 1), roughness=0.82),
             piling=mat_pbr("piling_creosote", color=lin("#2A2420"), roughness=0.92),
             white=mat_pbr("gull_white_paint", color=lin("#EDEBE3"), roughness=0.55),
             teal=mat_pbr("harbor_teal_paint", color=lin("#1F6F6B"), roughness=0.5),
             red=mat_pbr("enamel_red", color=lin("#B8322A"), roughness=0.4),
             green=mat_pbr("hull_green", color=lin("#1F4F3A"), roughness=0.45),
             rubber=mat_pbr("tire_rubber", color=lin("#151516"), roughness=0.9),
             chrome=mat_pbr("chrome", color=(0.8, 0.8, 0.82), roughness=0.15, metallic=1.0),
             glass=mat_pbr("win_glass_dark", color=lin("#2A3A40"), roughness=0.05),
             corr=mat_pbr("corrugated_paint", **dtex("corrugated_paint"), color=(1, 1, 1), roughness=0.62, metallic=0.35),
             corr_dark=mat_pbr("corr_dark", **dtex("corrugated_paint"), color=(0.4, 0.42, 0.44), roughness=0.6, metallic=0.4),
             yel=mat_pbr("safety_yellow_paint", color=lin("#E0B020"), roughness=0.55),
             bleach=mat_pbr("driftwood_bleached", **dtex("weathered_cedar"), color=(0.95, 0.93, 0.9), roughness=0.95))
    return m
def lens(name, hexc, s=5.0): return mat_pbr("lens_" + name + "_" + hexc.strip("#"), color=lin(hexc), roughness=0.25, emission=lin(hexc), emission_strength=s)

# ---------------- waterfront ----------------
def pier_deck_segment(pid="pier_deck_segment", L=12.0, W=12.0):
    """12 m pier deck segment spanning Godot z -6..+6 (chain along +Z). ORIGIN = deck top centre; pilings hang 12 m down.
    Kick rails + galvanised hand rail both sides; walkable deck collider."""
    reset(); m = hmats(); mb = TMB(); random.seed(5)
    y = -L / 2
    while y < L / 2 - 0.01:
        bx(mb, -W / 2, W / 2, y + 0.01, y + 0.29, -0.09, 0.0, m["planks"], 1.6, True); y += 0.3
    for x in (-W / 2 + 0.3, -W / 6, W / 6, W / 2 - 0.3): bx(mb, x - 0.15, x + 0.15, -L / 2, L / 2, -0.55, -0.09, m["cedar"], 1.5)  # stringers
    for yy in (-L / 2 + 1.0, 0.0 + 1.0, L / 2 - 2.0):
        bx(mb, -W / 2 - 0.2, W / 2 + 0.2, yy - 0.2, yy + 0.2, -0.95, -0.55, m["cedar"], 1.5)                                      # pile caps
        for x in (-W / 2 + 0.3, -W / 6, W / 6, W / 2 - 0.3):
            tube(mb, [Vector((x + random.uniform(-.05, .05), yy, -12.0)), Vector((x, yy, -0.55))], [0.24, 0.21], 8, m["piling"], u_rep=1, v_len=2)
    for s in (-1, 1):
        x = s * (W / 2 - 0.12)
        bx(mb, x - 0.1, x + 0.1, -L / 2, L / 2, 0.0, 0.18, m["cedar"])
        for yy in np.arange(-L / 2 + 0.75, L / 2, 2.0) if False else [(-L / 2 + 0.75 + 2.0 * k) for k in range(6)]:
            tube(mb, [Vector((x, yy, 0.0)), Vector((x, yy, 1.07))], [0.035, 0.035], 6, m["galv"], u_rep=1, v_len=1)
        tube(mb, [Vector((x, -L / 2, 1.07)), Vector((x, L / 2, 1.07))], [0.03, 0.03], 6, m["galv"], u_rep=1, v_len=1)
        tube(mb, [Vector((x, -L / 2, 0.55)), Vector((x, L / 2, 0.55))], [0.02, 0.02], 6, m["galv"], u_rep=1, v_len=1)
    mb.done(pid)
    cbox(pid + "_deck_col", -W / 2, W / 2, -L / 2, L / 2, -0.6, 0.0)
    for s in (-1, 1): cbox(pid + "_rail_col_%d" % (s + 1), s * (W / 2 - 0.2) - 0.08, s * (W / 2 - 0.2) + 0.08, -L / 2, L / 2, 0.0, 1.1)
    export(pid, {"origin": "deck_top_centre", "length_m": L, "width_m": W, "chain_axis": "+Z", "piling_depth_m": 12.0})

def gull_tower(pid="gull_tower"):
    """Pier-end lookout (5 x 5 m, 17 m): timber legs, stair flight to a 9 m deck, white clapboard cabin, teal hip roof,
    weather-vane gull, warm cabin windows (win_sash). Origin = deck level."""
    reset(); m = hmats(); mb = TMB(); S = 2.4
    for x in (-S, S):
        for y in (-S, S): bx(mb, x - 0.18, x + 0.18, y - 0.18, y + 0.18, 0, 9.0, m["cedar"], 1.0)
    for z in (3.0, 6.0):
        for s in (-1, 1):
            bx(mb, -S, S, s * S - 0.08, s * S + 0.08, z - 0.12, z + 0.12, m["cedar"]); bx(mb, s * S - 0.08, s * S + 0.08, -S, S, z - 0.12, z + 0.12, m["cedar"])
    bx(mb, -S - 0.6, S + 0.6, -S - 0.6, S + 0.6, 8.8, 9.1, m["planks"], 1.6)
    bx(mb, -S + 0.2, S - 0.2, -S + 0.2, S - 0.2, 9.1, 12.0, m["white"], 2.0)          # cabin
    for f, c in (("-y", (0, -S + 0.18, 10.7)), ("+y", (0, S - 0.18, 10.7)), ("+x", (S - 0.18, 0, 10.7)), ("-x", (-S + 0.18, 0, 10.7))):
        wcard(mb, c, 2.6, 1.3, m["sash"], f, SASH[0])
    # hip roof
    apex = Vector((0, 0, 14.2)); R = S + 0.5
    for a, b in (((-R, -R), (R, -R)), ((R, -R), (R, R)), ((R, R), (-R, R)), ((-R, R), (-R, -R))):
        p0, p1 = Vector((a[0], a[1], 12.0)), Vector((b[0], b[1], 12.0)); n = (p1 - p0).cross(apex - p0).normalized()
        poly(mb, [p0, p1, apex], n, m["teal"], [(0, 0), (1, 0), (0.5, 1)])
    tube(mb, [apex, apex + Vector((0, 0, 1.6))], [0.03, 0.03], 6, m["galv"], u_rep=1, v_len=1)
    bx(mb, -0.45, 0.45, -0.04, 0.04, 15.5, 15.75, m["white"])                            # gull vane (flat)
    # stair flight along the west side (deck -> 8.8)
    n = 22
    for k in range(n):
        z = (k + 1) * 8.8 / (n + 1); y = S + 0.6 - k * (2 * S + 1.2) / n
        bx(mb, -S - 1.6, -S - 0.3, y - 0.14, y + 0.14, z - 0.05, z + 0.05, m["planks"])
    for x in (-S - 1.6, -S - 0.3): tube(mb, [Vector((x, S + 0.6, 0.0)), Vector((x, -S - 0.6, 8.8))], [0.05, 0.05], 6, m["cedar"], u_rep=1, v_len=1)
    mb.done(pid)
    for x in (-S, S):
        for y in (-S, S): cbox(pid + "_leg_%d_%d" % (x > 0, y > 0), x - 0.2, x + 0.2, y - 0.2, y + 0.2, 0, 9.0)
    cbox(pid + "_deck_col", -S - 0.6, S + 0.6, -S - 0.6, S + 0.6, 8.8, 9.1); cbox(pid + "_cabin_col", -S + 0.2, S - 0.2, -S + 0.2, S - 0.2, 9.1, 12.0)
    b = (0, -S - 0.7, 11.0); anchor(pid + "_light_anchor", b)
    export(pid, {"footprint_m": [6.0, 6.0], "height_m": 15.8, "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFC48A"})

def plaza_skate_ledge(pid="plaza_skate_ledge"):
    """Pier-plaza skate ledge: 6 x 0.6 x 0.45 m cast concrete with galvanised angle coping both edges + a low manual pad behind.
    Grindable: coping edges at y = +-0.3, top 0.45 m."""
    reset(); m = hmats(); mb = TMB()
    bx(mb, -3, 3, -0.3, 0.3, 0, 0.45, m["conc"], 1.0, True)
    for s in (-1, 1): bx(mb, -3, 3, s * 0.3 - 0.03, s * 0.3 + 0.03, 0.40, 0.47, m["galv"])
    bx(mb, -2.0, 2.0, 1.2, 3.2, 0, 0.18, m["conc"], 1.2, True)                     # manual pad
    for s in (-1, 1): bx(mb, -2.0, 2.0, 1.2 if s < 0 else 3.2, (1.2 if s < 0 else 3.2) + 0.05 * -s, 0.13, 0.2, m["galv"])
    mb.done(pid)
    cbox(pid + "_col", -3, 3, -0.3, 0.3, 0, 0.47); cbox(pid + "_pad_col", -2, 2, 1.2, 3.2, 0, 0.2)
    export(pid, {"footprint_m": [6.0, 3.8], "height_m": 0.47, "grind_edges_godot": [[[-3, 0.47, -0.3], [3, 0.47, -0.3]], [[-3, 0.47, 0.3], [3, 0.47, 0.3]]]})

def promenade_rail(pid="promenade_rail", L=6.0):
    """6 m seawall cap + galvanised rail (chain along X). Front (+Z) faces the water side."""
    reset(); m = hmats(); mb = TMB()
    bx(mb, -L / 2, L / 2, -0.35, 0.35, -0.6, 0.25, m["conc"], 1.5)
    for k in range(4):
        x = -L / 2 + 0.75 + k * 1.5; tube(mb, [Vector((x, -0.1, 0.25)), Vector((x, -0.1, 1.1))], [0.035, 0.035], 6, m["galv"], u_rep=1, v_len=1)
    for z in (1.1, 0.68): tube(mb, [Vector((-L / 2, -0.1, z)), Vector((L / 2, -0.1, z))], [0.03, 0.03], 6, m["galv"], u_rep=1, v_len=1)
    mb.done(pid); cbox(pid + "_col", -L / 2, L / 2, -0.35, 0.35, -0.6, 1.12)
    export(pid, {"length_m": L, "chain_axis": "+X", "height_m": 1.1})

def harbor_bench(pid="harbor_bench"):
    reset(); m = hmats(); mb = TMB()
    for x in (-0.8, 0.8): bx(mb, x - 0.05, x + 0.05, -0.25, 0.25, 0, 0.45, m["steel"])
    for k in range(4): bx(mb, -1.0, 1.0, -0.24 + k * 0.125, -0.14 + k * 0.125, 0.42, 0.47, m["cedar"])
    for k in range(2): bx(mb, -1.0, 1.0, 0.24, 0.29, 0.62 + k * 0.17, 0.74 + k * 0.17, m["cedar"])
    mb.done(pid); cbox(pid + "_col", -1, 1, -0.26, 0.3, 0, 0.47)
    export(pid, {"footprint_m": [2.0, 0.6], "height_m": 0.95})

def pier_lamp(pid="pier_lamp"):
    """4.2 m harbour lantern post (warm LED 3000 K), globe lens."""
    reset(); m = hmats(); mb = TMB(); L = lens("pier", "#FFD0A0", 6.0)
    tube(mb, [Vector((0, 0, 0)), Vector((0, 0, 3.7))], [0.07, 0.05], 8, m["teal"], u_rep=1, v_len=1)
    bx(mb, -0.12, 0.12, -0.12, 0.12, 3.7, 3.78, m["teal"])
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.22)
    for v in bm.verts: v.co.z += 4.0
    me = bpy.data.meshes.new("globe"); bm.to_mesh(me); bm.free(); me.materials.append(L)
    ob = bpy.data.objects.new(pid + "_globe", me); bpy.context.scene.collection.objects.link(ob); me.uv_layers.new(name="UVMap")
    bx(mb, -0.14, 0.14, -0.14, 0.14, 4.22, 4.3, m["teal"])
    mb.done(pid); b = (0, 0, 4.0); anchor(pid + "_light_anchor", b); collider_cyl(pid + "_col", 3.8, 0.08)
    export(pid, {"height_m": 4.3, "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFD0A0", "kelvin": 3000})

def ferry_terminal(pid="ferry_terminal"):
    """Strait Ferry terminal: 18 x 10 m glazed waiting room under a butterfly roof + the overhead walkway tower stub. Front +Z = land side."""
    reset(); m = hmats(); mb = TMB(); W, D = 18.0, 10.0
    bx(mb, -W / 2, W / 2, -D / 2, D / 2, 0, 0.4, m["conc"], 2.0, True)
    for s in (-1, 1): bx(mb, -W / 2, W / 2, s * D / 2 - 0.1, s * D / 2 + 0.1, 0.4, 1.0, m["white"])
    for s in (-1, 1): bx(mb, s * W / 2 - 0.15, s * W / 2 + 0.15, -D / 2, D / 2, 0.4, 4.2, m["white"], 2.0)
    for f, y in (("-y", -D / 2 - 0.12), ("+y", D / 2 + 0.12)):
        for k in range(5): wcard(mb, (-W / 2 + 1.8 + k * 3.6, y, 2.6), 3.3, 3.0, m["shop"], f, (0, 0.1, 1, 0.9))
    for s in (-1, 1):   # butterfly roof halves
        box(mb, (s * W / 4, 0, 4.55), (W / 2 + 0.6, D + 1.6, 0.18), m["teal"], rot=Matrix.Rotation(math.radians(-6 * s), 3, "Y"))
    bx(mb, -1.5, 1.5, D / 2 - 3, D / 2, 4.2, 9.0, m["white"], 2.0)                     # walkway tower stub
    bx(mb, -1.2, 1.2, -D / 2 - 14, D / 2 - 3, 7.0, 9.2, m["galv"], 2.0)               # overhead walkway toward the slip
    mb.done(pid)
    cbox(pid + "_col", -W / 2, W / 2, -D / 2, D / 2, 0, 4.4); b = (0, D / 2 + 1.0, 4.0); anchor(pid + "_light_anchor", b)
    export(pid, {"footprint_m": [W, D + 14], "height_m": 9.2, "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFE6CC"})

def ferry_slip(pid="ferry_slip"):
    """Car-ferry slip: 24 m hinged transfer span on a lift-tower frame + two timber dolphins. Origin = shore end, span runs +Z (seaward)."""
    reset(); m = hmats(); mb = TMB(); L = 24.0
    bx(mb, -5, 5, -L, 0, 1.6, 2.1, m["conc"], 2.0)
    for s in (-1, 1): bx(mb, s * 5 - 0.15, s * 5 + 0.15, -L, 0, 2.1, 3.0, m["galv"])
    for s in (-1, 1):
        for yy in (-L + 1, -L + 3):
            bx(mb, s * 6.5 - 0.4, s * 6.5 + 0.4, yy - 0.4, yy + 0.4, -6, 12, m["galv"], 2.0)
    bx(mb, -7, 7, -L + 0.5, -L + 3.5, 11.6, 12.4, m["galv"], 2.0)
    for s in (-1, 1):   # dolphins (piling clusters)
        for k in range(7):
            a = k * 2 * math.pi / 7; c = Vector((s * 14 + math.cos(a) * 1.0, -L - 6 + math.sin(a) * 1.0, 0))
            tube(mb, [c + Vector((0, 0, -8)), Vector((s * 14, -L - 6, 4.0))], [0.25, 0.22], 8, m["piling"], u_rep=1, v_len=2)
    mb.done(pid); cbox(pid + "_deck_col", -5, 5, -L, 0, 1.6, 2.1)
    export(pid, {"origin": "shore_end_top_of_seawall", "span_m": L, "front": "+Z = shore, span toward Blender -Y?"})

def strait_ferry(pid="strait_ferry"):
    """M/V Salt Kestrel: 104 m double-ended car ferry (skyline / docked prop, not drivable). Origin = waterline centre; bow along +-Y (Blender)."""
    reset(); m = hmats(); mb = TMB(); L, B = 104.0, 20.0
    nm = mat_pbr("ferry_name_board", **htex("ferry_name"), color=(1, 1, 1), roughness=0.5)
    win = mat_emit_tex("win_ferry_strip", os.path.join(HT, "ferry_windows.png"), 1.6)
    st = 24
    def half_w(t): return B / 2 * (1 - abs(t) ** 6) ** 0.5
    rings = []
    for k in range(st + 1):
        t = -1 + 2 * k / st; y = t * L / 2; w = max(half_w(t), 0.8)
        rings.append([Vector((-w, y, 6.0)), Vector((-w * 0.92, y, -1.0)), Vector((-w * 0.55, y, -3.6)), Vector((w * 0.55, y, -3.6)), Vector((w * 0.92, y, -1.0)), Vector((w, y, 6.0))])
    for k in range(st):
        for j in range(5):
            a, b, c, d = rings[k][j], rings[k][j + 1], rings[k + 1][j + 1], rings[k + 1][j]
            mat = m["green"] if j in (1, 2, 3) else m["white"]
            quad_n(mb, a, b, c, d, mat, n=((b - a).cross(d - a)).normalized())
    # main deck + superstructure decks
    bx(mb, -B / 2 + 0.3, B / 2 - 0.3, -L / 2 + 6, L / 2 - 6, 5.8, 6.0, m["conc"])
    for k, (h, l, w) in enumerate(((6.0, 80, 18.6), (12.0, 64, 16.0), (16.0, 34, 13.0))):
        z0 = 6.0 + sum(x[0] for x in ((6.0, 0, 0), (6.0, 0, 0), (4.0, 0, 0))[:k]) if False else [6.0, 12.0, 16.5][k]
        hh = [6.0, 4.5, 3.2][k]
        bx(mb, -w / 2, w / 2, -l / 2, l / 2, z0, z0 + hh, m["white"], 3.0)
        for s in (-1, 1): wcard(mb, (s * (w / 2 + 0.02), 0, z0 + hh * 0.55), l - 4, 1.4, win, "+x" if s > 0 else "-x")
    for s in (-1, 1): wcard(mb, (s * (B / 2 + 0.05), -L / 4, 3.4), 30, 3.6, nm, "+x" if s > 0 else "-x")
    for s in (-1, 1): bx(mb, -5, 5, s * 15 - 2, s * 15 + 2, 19.7, 21.0, m["white"]); bx(mb, -4.6, 4.6, s * 15 - 2.05, s * 15 + 2.05, 20.0, 20.8, m["glass"])   # wheelhouses both ends
    cyl(mb, (0, 0, 19.7), 1.8, 6.0, 10, m["green"]); cyl(mb, (0, 0, 25.6), 1.9, 0.6, 10, m["steel"])
    mb.done(pid)
    export(pid, {"origin": "waterline_centre", "length_m": L, "beam_m": B, "name": "M/V Salt Kestrel (fictional)", "drivable": False})

def marina_float(pid="marina_float"):
    """24 m marina float with 3 finger piers (east side), cleats and two guide piles. Origin = deck top centre (floats at sea + 0.45)."""
    reset(); m = hmats(); mb = TMB(); L = 24.0
    bx(mb, -1.2, 1.2, -L / 2, L / 2, -0.35, 0.0, m["planks"], 1.6)
    bx(mb, -1.25, 1.25, -L / 2, L / 2, -0.6, -0.35, m["white"], 2.0)
    for k in range(3):
        y = -L / 2 + 4 + k * 8; bx(mb, 1.2, 8.2, y - 0.6, y + 0.6, -0.3, 0.0, m["planks"], 1.6)
        for x in (3.0, 7.6): bx(mb, x - 0.1, x + 0.1, y - 0.05, y + 0.05, 0.0, 0.12, m["galv"])
    for y in (-L / 2 + 1, L / 2 - 1): tube(mb, [Vector((-1.6, y, -6)), Vector((-1.6, y, 3.0))], [0.25, 0.25], 8, m["piling"], u_rep=1, v_len=2)
    mb.done(pid); cbox(pid + "_col", -1.2, 1.2, -L / 2, L / 2, -0.4, 0.0)
    for k in range(3): y = -L / 2 + 4 + k * 8; cbox(pid + "_finger_%d" % k, 1.2, 8.2, y - 0.6, y + 0.6, -0.3, 0.0)
    export(pid, {"origin": "deck_top_centre", "length_m": L})

def small_boat(pid="small_boat"):
    """7 m aluminium/fibreglass skiff with a tiny wheelhouse. Origin waterline centre, bow -Y (Godot +Z)."""
    reset(); m = hmats(); mb = TMB(); L, B = 7.0, 2.4; st = 10
    rings = []
    for k in range(st + 1):
        t = k / st; y = -L / 2 + t * L; w = B / 2 * (math.sin(min(1, (1 - t) * 1.6 + 0.15) * math.pi / 2) if t > 0.3 else 1.0)
        rings.append([Vector((-w, y, 0.9)), Vector((-w * 0.8, y, -0.2)), Vector((0, y, -0.45)), Vector((w * 0.8, y, -0.2)), Vector((w, y, 0.9))])
    rings.reverse()
    for k in range(st):
        for j in range(4):
            a, b, c, d = rings[k][j], rings[k][j + 1], rings[k + 1][j + 1], rings[k + 1][j]
            quad_n(mb, a, b, c, d, m["white"] if j in (0, 3) else m["teal"], n=((b - a).cross(d - a)).normalized())
    bx(mb, -B / 2 + 0.1, B / 2 - 0.1, -L / 2 + 0.3, L / 2 - 1.5, 0.3, 0.4, m["planks"])
    bx(mb, -0.8, 0.8, 0.2, 1.8, 0.4, 2.0, m["white"]); bx(mb, -0.82, 0.82, 0.15, 0.25, 1.2, 1.85, m["glass"])
    mb.done(pid); export(pid, {"origin": "waterline_centre", "length_m": L})

def driftwood(pid, seed, L, r):
    """bleached driftwood log with a root flare; lies along X. Collider = capsule-ish box."""
    reset(); m = hmats(); mb = TMB(); random.seed(seed)
    pts = []; rad = []
    for k in range(9):
        t = k / 8; pts.append(Vector((-L / 2 + t * L, random.uniform(-0.25, 0.25), r * 0.8 + math.sin(t * 3.0 + seed) * 0.08)))
        rad.append(r * (1.0 - 0.45 * t) * random.uniform(0.9, 1.1))
    rad[0] *= 1.6
    tube(mb, pts, rad, 10, m["bleach"], u_rep=1, v_len=1.6)
    for k in range(5):   # root stubs
        a = k * 2 * math.pi / 5 + seed; d = Vector((-0.4, math.cos(a), math.sin(a)))
        tube(mb, [pts[0], pts[0] + d * r * 2.6], [r * 0.35, r * 0.08], 6, m["bleach"], u_rep=1, v_len=1)
    mb.done(pid); cbox(pid + "_col", -L / 2, L / 2, -r, r, 0, r * 1.7)
    export(pid, {"footprint_m": [L, 2 * r], "height_m": 2 * r})

def hookline_light(pid="hookline_light"):
    """Hookline Light: 13 m white octagonal tower, red gallery + lantern roof, LED beacon (lens_*). Origin = ground."""
    reset(); m = hmats(); mb = TMB(); L = lens("beacon", "#FFF1D6", 12.0)
    seg = 8
    tube(mb, [Vector((0, 0, 0)), Vector((0, 0, 10.0))], [1.9, 1.3], seg, m["white"], u_rep=2, v_len=3)
    cyl(mb, (0, 0, 10.0), 2.0, 0.25, seg, m["red"])
    for k in range(12):
        a = k * 2 * math.pi / 12; tube(mb, [Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, 10.25)), Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, 11.2))], [0.025, 0.025], 4, m["steel"], u_rep=1, v_len=1)
    cyl(mb, (0, 0, 10.25), 1.0, 1.6, seg, L, top=False)
    apex = Vector((0, 0, 13.0))
    for k in range(seg):
        a0, a1 = k * 2 * math.pi / seg, (k + 1) * 2 * math.pi / seg
        p0 = Vector((math.cos(a0) * 1.3, math.sin(a0) * 1.3, 11.85)); p1 = Vector((math.cos(a1) * 1.3, math.sin(a1) * 1.3, 11.85))
        poly(mb, [p0, p1, apex], (p1 - p0).cross(apex - p0).normalized(), m["red"], [(0, 0), (1, 0), (0.5, 1)])
    bx(mb, -0.5, 0.5, -1.95, -1.6, 0, 2.1, m["teal"])   # door
    mb.done(pid); b = (0, 0, 11.0); anchor(pid + "_light_anchor", b); collider_cyl(pid + "_col", 10.0, 1.9)
    export(pid, {"height_m": 13.2, "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFF1D6", "footprint_m": [4.0, 4.0]})

# ---------------- job buildings (walk-in) ----------------
def _walls(pid, mb, mat, W, D, H, t, door_gaps, cols, inner_mat=None):
    """perimeter walls as boxes with door gaps; door_gaps = {"-y": [(x0,x1,h)], ...}. Adds one convex collider per wall run."""
    runs = {"-y": (-W / 2, W / 2), "+y": (-W / 2, W / 2), "-x": (-D / 2, D / 2), "+x": (-D / 2, D / 2)}
    for side, (a0, a1) in runs.items():
        gaps = sorted(door_gaps.get(side, [])); cur = a0; segs = []
        for g0, g1, gh in gaps: segs.append((cur, g0, 0.0)); segs.append((g0, g1, gh)); cur = g1
        segs.append((cur, a1, 0.0))
        for s0, s1, z0 in segs:
            if s1 - s0 < 0.01: continue
            if side in ("-y", "+y"):
                y = -D / 2 if side == "-y" else D / 2; e = (s0, s1, y - t / 2, y + t / 2)
            else:
                x = -W / 2 if side == "-x" else W / 2; e = (x - t / 2, x + t / 2, s0, s1)
            bx(mb, e[0], e[1], e[2], e[3], z0, H, mat, 2.0); cols.append((e[0], e[1], e[2], e[3], z0, H))
def _cols(pid, cols):
    for i, c in enumerate(cols): cbox("%s_wall_%02d" % (pid, i), *c)

def job_corner_cafe(pid="job_corner_cafe"):
    """Gull & Grind cafe (14 x 16 m, front +Z): teal clapboard corner cafe with big storefront glass, awning, script sign.
    WALK-IN: door gap 1.8 m at x=+3.6 on the front, counter + espresso machine + pastry case + menu board, 3 tables / 9 stools,
    window bench, pendant light anchors (interior_lights), barista work-station marker (work_station)."""
    reset(); m = hmats(); mb = TMB(); W, D, H, t = 14.0, 16.0, 4.6, 0.25; F = -D / 2
    clap_t = mat_pbr("clapboard_teal", **ttex("clapboard_paint"), color=(0.55, 0.85, 0.82), roughness=0.8)
    floor = mat_pbr("cafe_floor_checker", **htex("cafe_floor_checker"), color=(1, 1, 1), roughness=0.4)
    menu = mat_emit_tex("cafe_menu_board", os.path.join(HT, "cafe_menu_board.png"), 0.6)
    sign = mat_emit_tex("sign_gull_grind", os.path.join(HT, "sign_gull_grind.png"), 0.9)
    plaster = mat_pbr("plaster_warm", color=lin("#E8DCC4"), roughness=0.85)
    awn = mat_pbr("awning_canvas_red", **ttex("awning_canvas_red", False), color=(1, 1, 1), roughness=0.9) if os.path.exists(os.path.join(TT, "awning_canvas_red.png")) else m["awn"]
    case = mat_pbr("pastry_case_glow", color=lin("#FFE7C2"), roughness=0.1, emission=lin("#FFD9A0"), emission_strength=1.2)
    cols = []
    bx(mb, -W / 2 - 0.2, W / 2 + 0.2, -D / 2 - 0.2, D / 2 + 0.2, -0.3, 0.15, m["conc"], 2.0, True)
    bx(mb, -W / 2 + t / 2, W / 2 - t / 2, -D / 2 + t / 2, D / 2 - t / 2, 0.15, 0.17, floor, 4.0)
    # front: low knee wall + storefront glass with a door gap; sides/back clapboard
    DX0, DX1 = 2.7, 4.5
    _walls(pid, mb, clap_t, W, D, H, t, {"-y": [(-W / 2 + 0.6, DX0, 3.2), (DX0, DX1, 2.6), (DX1, W / 2 - 0.6, 3.2)]}, cols)
    for x0, x1 in ((-W / 2 + 0.6, DX0), (DX1, W / 2 - 0.6)):
        bx(mb, x0, x1, F - t / 2, F + t / 2, 0.15, 0.6, m["trim"]); cols.append((x0, x1, F - t / 2, F + t / 2, 0.0, 3.2))
        wcard(mb, ((x0 + x1) / 2, F - t / 2 - 0.01, 1.9), x1 - x0 - 0.1, 2.6, m["shop"], "-y", (0, 0.05, 1, 0.95))
        wcard(mb, ((x0 + x1) / 2, F + t / 2 + 0.01, 1.9), x1 - x0 - 0.1, 2.6, m["glass"], "+y")
    bx(mb, DX0 - 0.1, DX0, F - 0.15, F + 0.15, 0.15, 2.6, m["teal"]); bx(mb, DX1, DX1 + 0.1, F - 0.15, F + 0.15, 0.15, 2.6, m["teal"])
    bx(mb, DX0 - 0.1, DX1 + 0.1, F - 0.15, F + 0.15, 2.6, 2.75, m["teal"])
    # interior lining
    for (x0, x1, y0, y1) in ((-W / 2 + t / 2, -W / 2 + t / 2 + 0.02, -D / 2, D / 2), (W / 2 - t / 2 - 0.02, W / 2 - t / 2, -D / 2, D / 2), (-W / 2, W / 2, D / 2 - t / 2 - 0.02, D / 2 - t / 2)):
        bx(mb, x0, x1, y0, y1, 0.17, H, plaster, 2.0)
    bx(mb, -W / 2, W / 2, -D / 2, D / 2, H, H + 0.2, plaster, 3.0)                     # ceiling/roof slab
    bx(mb, -W / 2 - 0.1, W / 2 + 0.1, -D / 2 - 0.1, D / 2 + 0.1, H + 0.2, H + 0.35, m["roof"], 3.0)
    bx(mb, -W / 2 - 0.1, W / 2 + 0.1, F - 0.25, F + 0.05, H, H + 1.3, clap_t, 2.0)    # front parapet
    bx(mb, -W / 2 - 0.15, W / 2 + 0.15, F - 0.3, F + 0.05, H + 1.3, H + 1.42, m["trim"])
    # sign + awning
    bx(mb, -4.6, 4.6, F - 0.36, F - 0.26, H - 0.05, H + 1.2, m["teal"]); wcard(mb, (0, F - 0.38, H + 0.58), 8.8, 2.2, sign, "-y")
    awning(mb, m, -W / 2 + 0.5, W / 2 - 0.5, F - t / 2, 3.5, 1.6, 0.7, mat=awn)
    # counter (L-shape along the back-left), espresso machine, pastry case, menu board
    CY = D / 2 - 3.4
    bx(mb, -W / 2 + 0.3, 1.5, CY - 0.35, CY + 0.35, 0.17, 1.05, m["cedar"], 1.2); bx(mb, -W / 2 + 0.3, 1.6, CY - 0.42, CY + 0.42, 1.05, 1.1, m["conc"])
    cols.append((-W / 2 + 0.3, 1.6, CY - 0.42, CY + 0.42, 0.0, 1.1))
    bx(mb, -4.4, -3.4, CY - 0.25, CY + 0.25, 1.1, 1.62, m["chrome"]); bx(mb, -4.3, -3.5, CY - 0.3, CY - 0.2, 1.2, 1.3, m["steel"])
    for k in range(2): tube(mb, [Vector((-4.2 + k * 0.6, CY - 0.28, 1.3)), Vector((-4.2 + k * 0.6, CY - 0.42, 1.22))], [0.03, 0.03], 6, m["steel"], u_rep=1, v_len=1)
    bx(mb, -1.8, 0.8, CY - 0.4, CY + 0.2, 1.1, 1.7, case); bx(mb, -1.85, 0.85, CY - 0.45, CY + 0.25, 1.7, 1.74, m["chrome"])
    bx(mb, -W / 2 + 0.3, 1.5, D / 2 - 0.9, D / 2 - 0.3, 0.17, 0.95, m["cedar"])      # back bar
    for k in range(3): bx(mb, -6.0 + k * 1.6, -4.8 + k * 1.6, D / 2 - 0.45, D / 2 - 0.3, 1.5 + 0.0, 1.55, m["cedar"])
    wcard(mb, (-2.5, D / 2 - t / 2 - 0.04, 2.7), 3.0, 2.25, menu, "-y")
    # tables (3) + stools around them, window bench
    for i, (tx, ty) in enumerate(((3.6, 1.6), (0.0, -1.5), (4.2, -3.2))):
        cyl(mb, (tx, ty, 0.17), 0.06, 0.7, 8, m["steel"]); cyl(mb, (tx, ty, 0.87), 0.42, 0.04, 14, m["cedar"])
        for k in range(3):
            a = k * 2 * math.pi / 3 + i; sx, sy = tx + math.cos(a) * 0.75, ty + math.sin(a) * 0.75
            cyl(mb, (sx, sy, 0.17), 0.04, 0.45, 6, m["steel"]); cyl(mb, (sx, sy, 0.62), 0.19, 0.05, 10, m["teal"])
        cols.append((tx - 0.45, tx + 0.45, ty - 0.45, ty + 0.45, 0.0, 0.9))
    bx(mb, -W / 2 + 0.6, DX0 - 0.4, F + 0.3, F + 0.75, 0.17, 0.5, m["cedar"])
    # pendant lamps (glowing shades) over counter + tables
    shade = lens("cafe_pendant", "#FFC48A", 3.0)
    lights = []
    for (lx, ly) in ((-3.5, CY), (0.0, CY), (3.6, 1.6), (0.0, -1.5), (4.2, -3.2)):
        tube(mb, [Vector((lx, ly, H)), Vector((lx, ly, 2.75))], [0.008, 0.008], 4, m["steel"], u_rep=1, v_len=1)
        cyl(mb, (lx, ly, 2.45), 0.22, 0.3, 10, shade, top=True, bottom=True); lights.append(g_anchor((lx, ly, 2.35)))
    # back door (staff) gap closed -> just a door card
    bx(mb, 4.6, 5.6, D / 2 - t / 2 - 0.06, D / 2 - t / 2 - 0.02, 0.17, 2.2, m["teal"])
    mb.done(pid); _cols(pid, cols)
    cbox(pid + "_floor_col", -W / 2, W / 2, -D / 2, D / 2, -0.3, 0.17); cbox(pid + "_roof_col", -W / 2, W / 2, -D / 2, D / 2, H, H + 0.35)
    b = (0, F - 1.6, H + 1.0); anchor(pid + "_light_anchor", b)
    ws = g_anchor((-2.5, CY + 0.9, 0.17)); door = g_anchor(((DX0 + DX1) / 2, F, 0.17))
    export(pid, {"footprint_m": [W, D], "height_m": H + 1.42, "front": "+Z", "job_id": "corner_cafe", "sign": "Gull & Grind (fictional)",
                 "door_godot": door, "door_width_m": DX1 - DX0, "work_station_godot": ws, "work_station_facing_godot": [0, 0, -1],
                 "interior_lights_godot": lights, "interior_light_colour": "#FFC48A", "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFC48A",
                 "lightmap": "UV2 generated on import (static); interior lights bake_mode static"})

def job_auto_shop(pid="job_auto_shop"):
    """Hookline Auto (18 x 22 m, front +Z): corrugated two-bay garage + office. WALK-IN: two open roll-up bays (4.4 x 4.2 m) and an
    office door; two-post car lift with a car on it, tool chest, workbench, tyre stacks, oil drums, pegboard wall, fluorescent strips
    (interior_lights), mechanic work-station marker (work_station) at the lift."""
    reset(); m = hmats(); mb = TMB(); W, D, H, t = 18.0, 22.0, 5.6, 0.25; F = -D / 2
    sign = mat_emit_tex("sign_hookline_auto", os.path.join(HT, "sign_hookline_auto.png"), 0.9)
    floor = mat_pbr("shop_floor_epoxy", **htex("shop_floor_epoxy"), color=(1, 1, 1), roughness=0.35)
    wall = mat_pbr("auto_wall_atlas", **htex("auto_wall_atlas"), color=(1, 1, 1), roughness=0.8)
    strip = lens("shop_fluoro", "#F4F1E6", 4.0)
    carp = mat_pbr("car_paint_blue", color=lin("#2D5C8C"), roughness=0.3, metallic=0.6)
    cols = []
    bx(mb, -W / 2 - 0.2, W / 2 + 0.2, -D / 2 - 0.2, D / 2 + 0.2, -0.3, 0.12, m["conc"], 2.0, True)
    bx(mb, -W / 2 + t / 2, W / 2 - t / 2, -D / 2 + t / 2, D / 2 - t / 2, 0.12, 0.14, floor, 6.0)
    B1, B2, OD = (-7.8, -3.4), (-2.2, 2.2), (5.6, 6.8)
    _walls(pid, mb, m["corr"], W, D, H, t, {"-y": [(B1[0], B1[1], 4.2), (B2[0], B2[1], 4.2), (OD[0], OD[1], 2.3)]}, cols)
    for x0, x1 in (B1, B2):   # rolled-up door drums + yellow jamb bollards
        bx(mb, x0 - 0.1, x1 + 0.1, F - 0.35, F - 0.05, 4.2, 4.75, m["corr_dark"])
        for x in (x0 - 0.3, x1 + 0.3): cyl(mb, (x, F - 0.5, 0.12), 0.11, 1.0, 10, m["yel"])
    wcard(mb, ((OD[0] + OD[1]) / 2 + 2.2, F - t / 2 - 0.01, 2.0), 2.4, 1.4, m["shop"], "-y", (0, 0.15, 1, 0.75))     # office window
    for x0, x1, y0, y1 in ((-W / 2 + t / 2, -W / 2 + t / 2 + 0.02, -D / 2, D / 2), (W / 2 - t / 2 - 0.02, W / 2 - t / 2, -D / 2, D / 2)):
        bx(mb, x0, x1, y0, y1, 0.14, H, m["corr_dark"], 3.0)
    wcard(mb, (-2.5, D / 2 - t / 2 - 0.03, 2.2), 8.0, 4.0, wall, "-y", (0, 0, 0.5, 1)); wcard(mb, (-8.5 + 0.1, 3.0, 2.6), 3.0, 3.0, wall, "+x", (0.5, 0, 1, 1))
    # office partition (right side) with door gap
    bx(mb, 4.0, 4.15, F, F + 4.0, 0.14, 3.0, m["white"], 2.0); bx(mb, 4.0, 4.15, F + 5.2, F + 8.0, 0.14, 3.0, m["white"], 2.0); bx(mb, 4.0, W / 2, F + 7.9, F + 8.05, 0.14, 3.0, m["white"], 2.0)
    cols += [(4.0, 4.15, F, F + 4.0, 0.0, 3.0), (4.0, 4.15, F + 5.2, F + 8.0, 0.0, 3.0), (4.0, W / 2, F + 7.9, F + 8.05, 0.0, 3.0)]
    bx(mb, 5.5, 8.0, F + 5.0, F + 6.0, 0.14, 0.9, m["cedar"]); bx(mb, 5.4, 8.1, F + 4.9, F + 6.1, 0.9, 0.95, m["conc"])   # office counter
    # roof (monopitch) + front parapet + sign
    box(mb, (0, 0, H + 0.25), (W + 0.6, D + 0.6, 0.16), m["galv"], rot=Matrix.Rotation(math.radians(2.0), 3, "X"))
    bx(mb, -W / 2, W / 2, -D / 2, D / 2, H - 0.05, H, m["corr_dark"], 3.0)
    bx(mb, -W / 2 - 0.1, W / 2 + 0.1, F - 0.25, F + 0.05, H, H + 1.6, m["corr"], 3.0)
    bx(mb, -6.2, 6.2, F - 0.36, F - 0.26, H - 0.1, H + 1.5, m["red"]); wcard(mb, (0, F - 0.38, H + 0.7), 12.0, 3.0, sign, "-y")
    # two-post lift in bay 1 with a car on it
    lx = (B1[0] + B1[1]) / 2; ly = 2.0
    for s in (-1, 1):
        bx(mb, lx + s * 1.9 - 0.2, lx + s * 1.9 + 0.2, ly - 0.25, ly + 0.25, 0.14, 3.8, m["red"]); cols.append((lx + s * 1.9 - 0.25, lx + s * 1.9 + 0.25, ly - 0.3, ly + 0.3, 0.0, 3.8))
        for k in (-1, 1): bx(mb, lx + s * 1.9 - s * 0.1, lx + s * 0.6, ly + k * 0.9 - 0.06, ly + k * 0.9 + 0.06, 1.55, 1.65, m["steel"])
    bx(mb, lx - 2.0, lx + 2.0, ly - 0.2, ly + 0.2, 3.8, 4.0, m["red"])
    cz = 1.75   # car body (lifted)
    bx(mb, lx - 0.9, lx + 0.9, ly - 2.2, ly + 2.2, cz, cz + 0.75, carp); bx(mb, lx - 0.8, lx + 0.8, ly - 1.0, ly + 1.1, cz + 0.75, cz + 1.3, carp)
    bx(mb, lx - 0.76, lx + 0.76, ly - 1.02, ly + 1.12, cz + 0.85, cz + 1.22, m["glass"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = Vector((lx + sx * 0.85, ly + sy * 1.4, cz + 0.05)); tube(mb, [c - Vector((0.12 * sx, 0, 0)), c + Vector((0.12 * sx, 0, 0))], [0.33, 0.33], 12, m["rubber"], u_rep=1, v_len=1)
    # bay 2: empty with an oil-stained creeper + floor jack; workbench + tool chest + tyres + drums along the walls
    bx(mb, -W / 2 + 0.4, -W / 2 + 1.2, -2.0, 4.0, 0.14, 0.95, m["cedar"]); cols.append((-W / 2 + 0.3, -W / 2 + 1.25, -2.0, 4.0, 0.0, 0.95))
    bx(mb, -W / 2 + 0.35, -W / 2 + 1.25, -2.0, 4.0, 0.95, 1.0, m["steel"])
    bx(mb, 0.0, 1.6, D / 2 - 1.0, D / 2 - 0.35, 0.14, 1.2, m["red"]); bx(mb, 0.05, 1.55, D / 2 - 1.05, D / 2 - 0.3, 1.2, 1.6, m["red"])
    for k in range(6): bx(mb, 0.1, 1.5, D / 2 - 1.04, D / 2 - 1.01, 0.3 + k * 0.2, 0.36 + k * 0.2, m["chrome"])
    cols.append((0.0, 1.6, D / 2 - 1.05, D / 2 - 0.3, 0.0, 1.6))
    for (tx, ty, n) in ((3.0, D / 2 - 0.8, 5), (3.9, D / 2 - 0.8, 4), (-W / 2 + 0.8, -6.0, 3)):
        for k in range(n): c = Vector((tx, ty, 0.14 + 0.12 + k * 0.24)); tube(mb, [c - Vector((0, 0, 0.11)), c + Vector((0, 0, 0.11))], [0.34, 0.34], 14, m["rubber"], u_rep=1, v_len=1)
        cols.append((tx - 0.36, tx + 0.36, ty - 0.36, ty + 0.36, 0.0, 0.14 + n * 0.24))
    for k in range(3): cyl(mb, (6.5 + k * 0.7, D / 2 - 0.7, 0.14), 0.3, 0.9, 12, m["teal"] if k % 2 else m["red"])
    cols.append((6.1, 8.3, D / 2 - 1.1, D / 2 - 0.3, 0.0, 1.05))
    bx(mb, B2[0] + 1.2, B2[0] + 1.6, 0.0, 1.6, 0.14, 0.3, m["red"])   # floor jack
    lights = []
    for (fx, fy) in ((lx, -4.0), (lx, 5.0), (0.0, -4.0), (0.0, 5.0), (6.8, F + 4.0)):
        bx(mb, fx - 0.12, fx + 0.12, fy - 1.2, fy + 1.2, H - 0.45, H - 0.38, strip); bx(mb, fx - 0.15, fx + 0.15, fy - 1.25, fy + 1.25, H - 0.38, H - 0.33, m["steel"])
        lights.append(g_anchor((fx, fy, H - 0.6)))
    mb.done(pid); _cols(pid, cols)
    cbox(pid + "_floor_col", -W / 2, W / 2, -D / 2, D / 2, -0.3, 0.14); cbox(pid + "_roof_col", -W / 2, W / 2, -D / 2, D / 2, H, H + 0.4)
    b = (6.2, F - 0.6, 3.4); anchor(pid + "_light_anchor", b)
    ws = g_anchor((lx + 1.3, ly - 2.9, 0.14)); door = g_anchor(((B2[0] + B2[1]) / 2, F, 0.14))
    export(pid, {"footprint_m": [W, D], "height_m": H + 1.6, "front": "+Z", "job_id": "auto_shop", "sign": "Hookline Auto (fictional)",
                 "door_godot": door, "bays_godot": [g_anchor(((B1[0] + B1[1]) / 2, F, 0.14)), door], "office_door_godot": g_anchor(((OD[0] + OD[1]) / 2, F, 0.14)),
                 "work_station_godot": ws, "work_station_facing_godot": [-0.6, 0, -0.8], "interior_lights_godot": lights, "interior_light_colour": "#F4F1E6",
                 "light_anchor_godot": g_anchor(b), "lamp_colour": "#D9F2E6", "lightmap": "UV2 generated on import (static); interior lights bake_mode static"})

HBUILD = {
    "pier_deck_segment": lambda: pier_deck_segment(), "gull_tower": lambda: gull_tower(), "plaza_skate_ledge": lambda: plaza_skate_ledge(),
    "promenade_rail": lambda: promenade_rail(), "harbor_bench": lambda: harbor_bench(), "pier_lamp": lambda: pier_lamp(),
    "ferry_terminal": lambda: ferry_terminal(), "ferry_slip": lambda: ferry_slip(), "strait_ferry": lambda: strait_ferry(),
    "marina_float": lambda: marina_float(), "small_boat": lambda: small_boat(),
    "driftwood_log_a": lambda: driftwood("driftwood_log_a", 3, 7.5, 0.38), "driftwood_log_b": lambda: driftwood("driftwood_log_b", 9, 4.2, 0.26),
    "hookline_light": lambda: hookline_light(), "job_corner_cafe": lambda: job_corner_cafe(), "job_auto_shop": lambda: job_auto_shop(),
}
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for pid in (argv or list(HBUILD)): HBUILD[pid]()
