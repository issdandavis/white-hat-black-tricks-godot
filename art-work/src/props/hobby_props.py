"""Hobby / personality props for Jules's room (punch list #15): two guitar cases, a practice amp (generic brand "STORMFRONT"),
a stack of work caps with an original Night Owl Diner logo, a knight figurine, three sci-fi model-kit boxes and one built model ship.
(The "ZEUS: Chief Lightning Officer" poster is a 2D file: src/hobby_zeus_poster.py.)
usage: blender -b --python hobby_props.py     Sizes in mm; origin bottom centre; front = Blender -Y (+Z in Godot)."""
import sys, math, bmesh, bpy
import numpy as np
sys.path.insert(0, "/workspace/college-hacker-game/art-work/src/props")
import importlib, plib; importlib.reload(plib)
from plib import *
from quiet_props_helpers import ellipsoid
TX = ROOT + "/textures/"; OUT = "hobby"
import os; os.makedirs(ROOT + "/" + OUT, exist_ok=True)
STEEL = lambda n="Chrome": hmat(n, "#C8CBD0", 0.28, 1.0)

def outline(ctrl, L, n=90, sm=3):
    """case outline from (t, half-width) control points along its length L (mm). Returns the closed polygon, smoothed, with round ends."""
    t = np.linspace(0, 1, n); w = np.interp(t, [c[0] for c in ctrl], [c[1] for c in ctrl])
    k = np.exp(-0.5 * (np.arange(-6, 7) / sm) ** 2); k /= k.sum(); wp = np.pad(w, 6, mode="edge"); w = np.convolve(wp, k, "valid")
    w[0] *= 0.55; w[-1] *= 0.55
    xs = (t - 0.5) * L
    top = [(xs[i], w[i]) for i in range(n)]; bot = [(xs[i], -w[i]) for i in range(n - 1, -1, -1)]
    return top + bot, (lambda x: float(np.interp((x / L) + 0.5, t, w)))

def guitar_case(name, ctrl, L, shell_h, lid_h, tolex, extra, info):
    reset(); P = []
    pts, hw = outline(ctrl, L)
    body = img_mat("Case_Tolex", TX + tolex[0] + ".png", 0.78)
    trim = hmat("Case_Trim", tolex[1], 0.7)
    inn = hmat("Case_Seam", "#0E0E0F", 0.8)
    shell = slab("Shell", pts, 0, shell_h, body, bevel=4.0)
    lid = slab("Lid", [(x * 0.985, y * 0.985) for x, y in pts], shell_h + 6, shell_h + 6 + lid_h, body, bevel=6.0, taper=0.93)
    seam = slab("Seam", [(x * 1.004, y * 1.004) for x, y in pts], shell_h - 5, shell_h + 7, trim, bevel=1.5)
    P += [shell, lid, seam]
    # latches (3 on the front edge), chrome with a dark catch
    for xl in (-0.30 * L, 0.0, 0.30 * L):
        y = -hw(xl) * 1.004
        P.append(box("LatchBase", (xl, y - 1, shell_h - 1), (48, 5, 34), STEEL("Latch"), bevel=1.5, seg=2))
        P.append(box("LatchTab", (xl, y - 4, shell_h + 14), (40, 4, 22), STEEL("Latch"), bevel=1.2, seg=2))
        P.append(box("LatchKnob", (xl, y - 6.5, shell_h + 14), (14, 3, 8), hmat("Latch_Dark", "#2A2A2D", 0.5, 0.6), bevel=1.0, seg=2))
    # hinges on the back edge
    for xl in (-0.22 * L, 0.22 * L):
        y = hw(xl) * 1.004
        P.append(box("Hinge", (xl, y + 1.5, shell_h + 3), (46, 4, 26), STEEL("Hinge"), bevel=1.0, seg=2))
    # carry handle, front edge near the balance point
    hx = extra.get("handle_x", 0.0); hy = -hw(hx) * 1.004
    P.append(tube_path("Handle", [(hx - 52, hy - 3, shell_h + 12), (hx - 48, hy - 20, shell_h + 14), (hx - 30, hy - 32, shell_h + 12), (hx + 30, hy - 32, shell_h + 12), (hx + 48, hy - 20, shell_h + 14), (hx + 52, hy - 3, shell_h + 12)], 7.5, hmat("Case_Handle", "#1A1A1C", 0.65), ring=8))
    for sx in (-1, 1): P.append(box("HandleMount", (hx + sx * 54, hy - 2.5, shell_h + 12), (12, 6, 26), STEEL("Handle_Mount"), bevel=1.2, seg=2))
    # small feet on the underside, corner caps at both ends
    for xf in (-0.40 * L, 0.38 * L):
        for sy in (-1, 1): P.append(cyl("Foot", (xf, sy * hw(xf) * 0.7, 0.5), 8, 5, hmat("Case_Foot", "#2C2C2E", 0.6), seg=12))
    for xe, sg in ((-L / 2 + 6, -1), (L / 2 - 6, 1)):
        P.append(box("EndCap", (xe, 0, shell_h + 4), (14, 54, 38), STEEL("EndCap"), bevel=3.0, seg=3))
    # brand badge on the lid
    lb = hmat("Case_Badge", "#D9A62A", 0.4, 0.8)
    P.append(box("Badge", (extra.get("badge_x", -0.2 * L), -hw(extra.get("badge_x", -0.2 * L)) * 0.35, shell_h + 6 + lid_h * 0.93 + 0.2), (46, 18, 1.4), lb, bevel=0.4, seg=1))
    return export(name, OUT, P, extra=info)

AC = [(0, 52), (0.05, 64), (0.13, 55), (0.30, 56), (0.37, 88), (0.43, 150), (0.52, 168), (0.58, 140), (0.62, 132), (0.70, 170), (0.80, 204), (0.91, 198), (0.97, 150), (1.0, 100)]
EL = [(0, 50), (0.05, 62), (0.14, 52), (0.38, 50), (0.45, 72), (0.50, 146), (0.58, 160), (0.62, 128), (0.72, 162), (0.86, 168), (0.97, 140), (1.0, 80)]

def amp():
    reset(); P = []
    tol = img_mat("Amp_Tolex", TX + "tolex_black.png", 0.8); grl = img_mat("Amp_Grille", TX + "amp_grille.png", 0.95)
    W, D, H = 410, 215, 350
    P.append(box("Cabinet", (0, 0, H / 2 + 10), (W, D, H), tol, bevel=6.0, seg=3))
    P.append(box("Grille", (0, -D / 2 + 1.5, 120), (W - 52, 7, 216), grl, bevel=1.0, seg=1))
    P.append(box("GrillePiping", (0, -D / 2 + 3.5, 120), (W - 46, 3.2, 222), hmat("Amp_Piping", "#E4D9B8", 0.6), bevel=0.4, seg=1))
    P.append(box("GrilleInset", (0, -D / 2 + 4.0, 120), (W - 56, 3.0, 212), grl, bevel=0.3, seg=1))
    P.append(decal("Plate", (-W / 2 + 90, -D / 2 - 0.4, 40), 90, 22.5, img_mat("Amp_Plate", TX + "amp_plate.png", 0.5, 0.3, alpha=True), facing="-Y"))
    # control strip along the top front, tilted back slightly
    P.append(box("Panel", (0, -D / 2 + 30, H + 6), (W - 40, 50, 6), hmat("Amp_Panel", "#BFA46A", 0.4, 0.8), bevel=1.2, seg=2))
    for i, xk in enumerate((-132, -66, 0, 66, 132)):
        P.append(cyl(f"Knob{i}", (xk, -D / 2 + 34, H + 16), 12.5, 20, hmat("Amp_Knob", "#171719", 0.45), seg=24, r2=10.5, bevel=0.6))
        P.append(box(f"KnobTick{i}", (xk, -D / 2 + 34 - 5, H + 26.3), (2.2, 10, 1.2), hmat("Amp_KnobTick", "#F0E6C8", 0.5), seg=1))
    P.append(cyl("Jack", (-176, -D / 2 + 34, H + 12), 6, 8, STEEL("Amp_Jack"), seg=12))
    P.append(cyl("Pilot", (178, -D / 2 + 34, H + 12), 5, 4, hmat("Amp_Pilot", "#FF5A3C", 0.3, emit=(1.0, 0.18, 0.08)), seg=16))
    # top handle
    P.append(tube_path("Handle", [(-62, 0, H + 8), (-58, 0, H + 28), (58, 0, H + 28), (62, 0, H + 8)], 7, hmat("Amp_Handle", "#101012", 0.65), ring=8))
    for sx in (-1, 1): P.append(box("HandleBase", (sx * 64, 0, H + 8), (14, 34, 6), STEEL("Amp_HandleBase"), bevel=1.0, seg=2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(cyl("Foot", (sx * (W / 2 - 22), sy * (D / 2 - 22), 5), 10, 10, hmat("Amp_Foot", "#1B1B1D", 0.6), seg=14))
            P.append(box("Corner", (sx * (W / 2 - 4), sy * (D / 2 - 4), 20), (14, 14, 16), STEEL("Amp_Corner"), bevel=3.0, seg=3))
            P.append(box("CornerTop", (sx * (W / 2 - 4), sy * (D / 2 - 4), H + 5), (14, 14, 12), STEEL("Amp_Corner"), bevel=3.0, seg=3))
    return export("practice_amp", OUT, P, extra={"slot": "floor by the guitar cases / shelf", "note": "Generic 15 W practice combo, brand 'STORMFRONT' (our own name and plate). 410 x 215 x 380 mm. Knobs are separate nodes (Knob0-4) if anyone wants to turn them. The red pilot light is emissive."})

# ---------------- caps
def crown_r(z, R=92.0, Hc=80.0):
    a = math.asin(min(z / Hc, 1)); return R * math.cos(a) ** 0.62
def cap(i, col, logo, extras):
    objs = []; Hc = 80.0; R = 92.0
    prof = [(R + 1.0, 0.0)] + [(crown_r(z), z) for z in np.linspace(2, Hc, 14)] + [(0, Hc)]
    m = hmat(f"Cap_{col}", col, 0.9)
    crown = lathe(f"Crown{i}", prof, m, (0, 0, 0), seg=36, smooth_angle=60); objs.append(crown)
    objs.append(cyl(f"Button{i}", (0, 0, Hc + 1.2), 5.5, 5, m, seg=14))
    band = lathe(f"Sweat{i}", [(R + 1.4, -1.5), (R + 1.4, 7), (R - 3, 7), (R - 3, -1.5)], hmat(f"Cap_Band{i}", "#%02X%02X%02X" % tuple(int(int(col[k:k+2], 16) * 0.78) for k in (1, 3, 5)), 0.9), (0, 0, 0), seg=36); objs.append(band)
    # bill: curved half-ellipse slab, tilted down a little
    pts = [(88 * math.cos(a) * 1.0, -(26 + 74 * math.sin(a))) for a in np.linspace(0, math.pi, 22)]
    pts = [(x * 1.02, y) for x, y in pts] + [(-70, -6), (70, -6)][::-1]
    pts = [(88 * math.cos(a), -(10 + 80 * math.sin(a))) for a in np.linspace(0, math.pi, 24)]
    bill = slab(f"Bill{i}", pts, 0, 3.4, m, (0, -R + 10, 4), bevel=0.8)
    bill.rotation_euler[0] = math.radians(-14); bill.location.z = 5 * MM; objs.append(bill)
    # seams: 6 panel seams as thin tubes
    for k in range(6):
        a = math.pi * 2 * k / 6 + math.pi / 6
        pts3 = [(crown_r(z) * 1.003 * math.cos(a), crown_r(z) * 1.003 * math.sin(a), z) for z in np.linspace(3, Hc - 1, 10)]
        objs.append(tube_path(f"Seam{i}_{k}", pts3, 0.9, hmat(f"Cap_Seam{col}", col, 0.9, ), ring=4))
    if logo:
        bm = bmesh.new(); uv = bm.loops.layers.uv.verify(); nu, nv = 14, 14; vs = []
        for j in range(nv + 1):
            z = 30 + 40 * j / nv; row = []
            for k in range(nu + 1):
                th = math.radians(-38 + 76 * k / nu); r = crown_r(z) + 0.7
                row.append(bm.verts.new((r * math.sin(th) * MM, -r * math.cos(th) * MM, z * MM)))
            vs.append(row)
        for j in range(nv):
            for k in range(nu):
                f = bm.faces.new((vs[j][k], vs[j][k + 1], vs[j + 1][k + 1], vs[j + 1][k]))
                for l, (a_, b_) in zip(f.loops, ((k / nu, j / nv), ((k + 1) / nu, j / nv), ((k + 1) / nu, (j + 1) / nv), (k / nu, (j + 1) / nv))): l[uv].uv = (a_, b_)
        lm = img_mat(f"Cap_Logo{i}", TX + logo + ".png", 0.9, alpha=True)
        objs.append(plib._obj(f"Logo{i}", bm, lm))
    return objs

def cap_stack():
    reset(); P = []
    specs = [("#CE9C30", "cap_logo_navy"), ("#4A5568", "cap_logo_cream"), ("#6A7B68", "cap_logo_cream"), ("#8C9098", "cap_logo_navy"), ("#243454", "cap_logo_cream")]  # Dec 5: top cap is navy, mixed pile, tilted caps: reads as a heap of caps, not a burger
    for i, (col, logo) in enumerate(specs):
        objs = cap(i, col, logo if i == len(specs) - 1 else None, None)
        yaw = [25, -30, 14, -22, 6][i]
        tilt = [14, -16, 12, -10, 6][i]
        for o in objs:
            o.rotation_euler[1] += math.radians(tilt); o.rotation_euler[2] += math.radians(yaw); o.location.z += [0, 30, 60, 92, 124][i] * MM if o.parent is None else 0
            o.location.x += [-14, 12, -9, 10, 0][i] * MM; o.location.y += [0, 10, 4, 14, 8][i] * MM
            # rotate around z about origin: location offsets are small so rotate vector too
        # apply the yaw to locations too
        for o in objs:
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); x, y = o.location.x, o.location.y
            o.location.x, o.location.y = c * x - s * y, s * x + c * y
        P += objs
    return export("work_caps_stack", OUT, P, extra={"slot": "shelf, hook, or desk (a stack of five caps, the top one shows the logo)", "note": "Five nested 'work caps', ~190 mm across each, ~210 mm tall in the staggered stack. The top cap has the original Night Owl Diner owl badge on its front panel. All our own art."})

# ---------------- knight figurine
def knight():
    reset(); P = []
    steel = hmat("Kn_Steel", "#AEB4BC", 0.34, 0.9); gold = hmat("Kn_Gold", "#D9A62A", 0.35, 0.85); red = hmat("Kn_Red", "#B3362E", 0.7); base = hmat("Kn_Base", "#2E2218", 0.55); dark = hmat("Kn_Dark", "#14161A", 0.5)
    P.append(cyl("Base", (0, 0, 3), 30, 6, base, seg=32, bevel=1.2)); P.append(cyl("BaseRing", (0, 0, 6.4), 26, 1.6, gold, seg=32))
    for sx in (-1, 1):
        P.append(lathe(f"Leg{sx}", [(7.2, 6), (8.0, 20), (7.0, 32), (7.4, 40)], steel, (sx * 8.5, 0, 0), seg=14))
        P.append(box(f"Foot{sx}", (sx * 8.5, -4, 9), (14, 24, 7), steel, bevel=2.0, seg=2))
        P.append(ellipsoid(f"Knee{sx}", (sx * 8.5, -2, 26), 8.4, 8.4, 6, steel, seg=12, rings=6))
    P.append(lathe("Skirt", [(17, 38), (19, 50), (10, 56)], red, (0, 0, 0), seg=20))
    P.append(lathe("Torso", [(10, 52), (16, 64), (17, 82), (14, 92), (7, 96)], steel, (0, 0, 0), seg=20))
    P.append(box("Belt", (0, 0, 54), (30, 18, 3.5), gold, bevel=1.0, seg=1)); P.append(box("TabardFront", (0, -9.4, 74), (13, 1.8, 36), red, bevel=0.5, seg=1)); P.append(box("TabardBolt", (0, -10.5, 78), (2.2, 0.5, 12), gold, seg=1, rot=(0, 0, 0)))
    P.append(ellipsoid("Neck", (0, 0, 98), 6.5, 6.5, 5, steel, seg=12, rings=5))
    P.append(ellipsoid("Helmet", (0, 0, 108), 11.5, 12.5, 12.5, steel, seg=18, rings=8))
    P.append(box("Visor", (0, -11.2, 108), (17, 3, 3.4), dark, bevel=0.5, seg=1)); P.append(box("VisorSlit", (0, -11.9, 111), (3.0, 1.6, 8), dark, bevel=0.2, seg=1))
    P.append(box("HelmetCrest", (0, 0, 118), (2.2, 22, 6), gold, bevel=0.6, seg=1))
    P.append(ellipsoid("Plume", (0, 9, 121), 3.2, 17, 8.5, red, seg=10, rings=6, rot=(-14, 0, 0)))
    for sx in (-1, 1): P.append(ellipsoid(f"Shoulder{sx}", (sx * 18, 0, 90), 8, 8, 6.5, steel, seg=12, rings=6))
    P.append(tube_path("ArmL", [(-19, 0, 88), (-26, -4, 76), (-28, -14, 68)], 3.4, steel, ring=8))
    P.append(tube_path("ArmR", [(19, 0, 88), (26, -2, 76), (24, -12, 66)], 3.4, steel, ring=8))
    # shield, left arm, a rounded kite with a gold bolt
    sh = [(0, 18), (14, 12), (15, -6), (8, -22), (0, -28), (-8, -22), (-15, -6), (-14, 12)]
    P.append(slab("Shield", sh, 0, 2.6, red, (-30, -18, 66), bevel=0.8)); P[-1].rotation_euler = (math.radians(90), 0, math.radians(14)); P[-1].location = (-31 * MM, -20 * MM, 66 * MM)
    P.append(decal("ShieldBolt", (-31.4, -21.6, 70), 12, 20, hmat("Kn_ShieldBolt", "#D9A62A", 0.4, 0.8), facing="-Y"))
    # sword planted point-down in front of the base, held in the right hand
    P.append(box("Blade", (24, -13, 36), (3.2, 1.6, 66), steel, bevel=0.5, seg=1, rot=(0, 0, 0)))
    P.append(box("Guard", (24, -13, 70), (20, 3.2, 3.4), gold, bevel=0.7, seg=1)); P.append(cyl("Grip", (24, -13, 77), 1.8, 10, dark, seg=8)); P.append(cyl("Pommel", (24, -13, 83.5), 3, 4, gold, seg=10))
    return export("knight_figurine", OUT, P, extra={"slot": "shelf", "note": "Painted-metal knight figurine, ~140 mm tall with a plume, on a round 60 mm base. Left hand holds a red shield with a gold bolt, right hand a planted sword. Shield and sword are separate nodes."})

# ---------------- model kit boxes and a built ship
def kit_box(name, tex, nm):
    reset(); P = []
    W, D, H = 280, 190, 62
    side = hmat("Kit_Side", "#20233A", 0.6)
    P.append(box("BoxBody", (0, 0, H / 2), (W, D, H), side, bevel=1.2, seg=2))
    P.append(box("Lid", (0, 0, H - 4), (W + 3, D + 3, 14), side, bevel=0.8, seg=1))
    P.append(decal("LidArt", (0, 0, H + 3.05), W - 4, D - 4, img_mat("Kit_Art_" + nm, TX + tex + ".png", 0.5, 0.0), facing="+Z", rot=0))
    return export(name, OUT, P, extra={"slot": "shelf (stack a few, or stand one against the wall)", "note": "280 x 190 x 66 mm model-kit box. Lid art is original (" + nm + "). Sci-fi, snap-fit, no glue."})

def built_ship():
    reset(); P = []
    white = hmat("Ship_White", "#DCE0E6", 0.45, 0.1); red = hmat("Ship_Red", "#D8483E", 0.5); glass = hmat("Ship_Glass", "#5CB4DE", 0.15, 0.0, coat=0.6); dark = hmat("Ship_Dark", "#2A2E38", 0.5)
    P.append(lathe("Fuselage", [(0.1, -70), (7, -62), (12, -30), (13, 10), (9, 46), (3, 70), (0.1, 74)], white, (0, 0, 0), seg=20, rot=(90, 0, 0)))
    P.append(ellipsoid("Canopy", (0, -34, 10), 8, 22, 7, glass, seg=14, rings=6))
    wing = [(0, -10), (60, 24), (62, 44), (0, 40)]
    for sx in (-1, 1):
        pts = [(sx * x, y) for x, y in wing]; P.append(slab(f"Wing{sx}", pts[::sx] if sx < 0 else pts, 0, 2.4, white, (0, 0, 0), bevel=0.4))
        P.append(slab(f"Fin{sx}", [(sx * 12, 28), (sx * 36, 62), (sx * 36, 70), (sx * 12, 56)], 0, 2.0, red, (0, 0, 0), bevel=0.3))
        P.append(cyl(f"Engine{sx}", (sx * 14, 66, 0), 5, 16, dark, seg=12, axis="Y")); P.append(cyl(f"Glow{sx}", (sx * 14, 74.6, 0), 3.5, 1.2, hmat("Ship_Glow", "#FFB347", 0.3, emit=(1, 0.55, 0.15)), seg=12, axis="Y"))
        P.append(box(f"Stripe{sx}", (sx * 38, 22, 2.6), (18, 4, 0.6), red, seg=1))
    # stand: clear rod and round base
    for o in P: o.location.z += 62 * MM
    P.append(cyl("StandRod", (0, 6, 32), 2, 62, hmat("Ship_Stand", "#B8C0C8", 0.2, 0.5), seg=10)); P.append(cyl("StandBase", (0, 6, 2), 36, 4, dark, seg=28, bevel=0.8))
    return export("model_ship_built_starhawk", OUT, P, extra={"slot": "shelf (the one Jules finished)", "note": "Built Starhawk interceptor on a stand, ~150 mm long and 80 mm tall, nose to the front (-Y)."})

guitar_case("guitar_case_acoustic", AC, 1070, 62, 72, ("tolex_black", "#2A2A2C"), {"handle_x": 40, "badge_x": -330}, {"slot": "floor / leaning by the closet", "note": "Hard-shell acoustic guitar case lying flat, 1070 mm long, about 410 wide and 145 high. Black tolex, three chrome latches, handle on the front edge. Origin = bottom centre. No instrument inside (closed)."})
guitar_case("guitar_case_electric", EL, 990, 52, 56, ("tweed_cream", "#4A3022"), {"handle_x": 30, "badge_x": -300}, {"slot": "floor, stacked on the acoustic case or beside it", "note": "Cream tweed electric guitar case lying flat, 990 mm long, about 340 wide and 120 high, brown leather-look trim."})
amp(); cap_stack(); knight()
kit_box("model_kit_starhawk", "kit_art_starhawk", "STARHAWK"); kit_box("model_kit_moonhop", "kit_art_lander", "MOONHOP"); kit_box("model_kit_iron_kestrel", "kit_art_mech", "IRON KESTREL")
built_ship()
