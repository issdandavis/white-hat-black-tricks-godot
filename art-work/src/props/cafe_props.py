"""Mara's cafe props, original models, real-world sizes in mm. usage: blender -b --python cafe_props.py"""
import sys, math, random, bmesh, bpy
sys.path.insert(0, "/workspace/college-hacker-game/art-work/src/props")
import importlib, plib; importlib.reload(plib)
from plib import *
TX = ROOT + "/textures/"
random.seed(11)
OUT = "cafe"

def ring_slab(name, outer, inner, z0, z1, m, c=(0, 0, 0), bevel=0.0):
    bm = bmesh.new(); n = len(outer)
    ob_ = [bm.verts.new((p[0] * MM, p[1] * MM, z0 * MM)) for p in outer]; ot = [bm.verts.new((p[0] * MM, p[1] * MM, z1 * MM)) for p in outer]
    ib = [bm.verts.new((p[0] * MM, p[1] * MM, z0 * MM)) for p in inner]; it = [bm.verts.new((p[0] * MM, p[1] * MM, z1 * MM)) for p in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob_[i], ob_[j], ot[j], ot[i]))        # outer wall
        bm.faces.new((ib[j], ib[i], it[i], it[j]))          # inner wall
        bm.faces.new((ot[i], ot[j], it[j], it[i]))          # top
        bm.faces.new((ob_[j], ob_[i], ib[i], ib[j]))        # bottom
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = plib._obj(name, bm, m); ob.location = Vector(c) * MM
    if bevel: bevel_apply(ob, bevel)
    return plib._finish(ob)

ceramic = lambda: hmat("Ceramic_Cream", "#E8DFCE", 0.22, 0.0, coat=0.6)
steel = lambda: hmat("Steel_Brushed", "#C8CCD0", 0.38, 0.9)
glass = lambda: hmat("Glass_Clear", "#CFE3E6", 0.05, 0.0, alpha=0.22, spec=0.8)

def cup_saucer():
    reset(); parts = []
    cup = lathe("Cup", [(0, 5), (26, 5), (30, 6.5), (36, 19), (40, 45), (42, 66), (41, 67.5), (39.5, 66.5), (38.5, 62),
                        (37.5, 45), (33, 20), (0, 14)], ceramic(), seg=48)
    parts.append(cup)
    parts.append(lathe("Saucer", [(0, 0), (30, 0), (33, 2), (58, 8), (72, 15), (72.8, 16.3), (71.6, 16.6), (70, 15), (56, 10), (34, 6), (0, 5.2)], ceramic(), seg=64))
    parts.append(cyl("Coffee", (0, 0, 57), 38.7, 0.8, hmat("Coffee_Dark", "#3A2216", 0.12, 0.0, coat=1.0), seg=48))
    parts.append(torus_arc("Handle", (40, 0, 42), 17, 3.4, -95, 85, ceramic(), seg=18, ring=10, sx=0.9))
    sp = hmat("Steel_Spoon", "#C9CCD0", 0.25, 1.0)
    bowl = lathe("SpoonBowl", [(0, 0), (8, 0.5), (11, 1.4), (12, 2.8), (0, 3.0)], sp, c=(-33, -46, 10.6), seg=20)
    bowl.scale = (1.0, 0.62, 1.0); parts.append(bowl)
    parts.append(box("SpoonHandle", (12, -46, 12.4), (66, 4.6, 1.4), sp, bevel=0.5))
    # place spoon on the saucer rim side, lying along X
    return export("cafe_cup_saucer", OUT, parts, extra={"note": "ceramic cup 84 mm across the rim, 62 mm tall above its foot; saucer 145 mm"})

def togo_cup():
    reset(); parts = []
    paper = hmat("Paper_White", "#F2F0EA", 0.6)
    parts.append(lathe("PaperCup", [(0, 0), (27.5, 0), (28, 2), (44, 108), (46.2, 111), (45.3, 112.2), (43.5, 109), (27, 3), (0, 3)], paper, seg=56))
    parts.append(lathe("Sleeve", [(31.4, 30), (40.4, 76), (41.2, 76), (41.2 - 7.6 + 0.4, 30)], hmat("Kraft_Sleeve", "#B58A5C", 0.85), seg=56))
    parts.append(lathe("Lid", [(0, 117.5), (24, 118.5), (38, 117), (44.5, 114), (47.5, 110), (48, 112.2), (47, 118), (45, 120.5), (40, 121.5), (30, 120.8), (14, 121.8), (0, 121.6)],
                       hmat("Lid_Black", "#1E1E20", 0.5), seg=56))
    parts.append(lathe("SipHole", [(0, 121.65), (5.5, 121.65), (5.5, 121.9), (0, 121.9)], hmat("Lid_Hole", "#050505", 0.8), c=(-26, 0, 0), seg=16))
    return export("cafe_togo_cup", OUT, parts, extra={"note": "12 oz paper cup with lid and kraft sleeve, 122 mm tall incl. lid, lid 96 mm across"})

def tray():
    reset(); parts = []
    wm = img_mat("Tray_Wood", TX + "wood_tray.png", 0.55)
    W, D = 450, 340
    out = rrect_pts(W, D, 28, 8); inn = rrect_pts(W - 12, D - 12, 22, 8)
    parts.append(slab("TrayBase", out, 0, 4, wm, bevel=1.2))
    parts.append(ring_slab("TrayRim", out, rrect_pts(W - 14, D - 14, 22, 8), 0, 24, wm, bevel=1.2))
    parts.append(slab("Liner", rrect_pts(W - 40, D - 40, 18, 6), 4, 5.2, hmat("Cork_Liner", "#6D4A33", 0.95), bevel=0.3))
    for sx in (-1, 1):  # cut-out hand grips are faked by a darker slot on each short end
        parts.append(box("Grip", (sx * (W / 2 - 4), 0, 16), (6.5, 120, 14), hmat("Grip_Slot", "#241711", 0.9), bevel=2.5, seg=3))
    return export("cafe_serving_tray", OUT, parts, extra={"note": "450 x 340 x 24 mm wooden cafe tray with a cork liner"})

def _wavy_slab(name, w, d, h, m, amp=1.2, bevel=1.5):
    ob = box(name, (0, 0, h / 2), (w, d, h), m)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=9, use_grid_fill=True)
    uv = bm.loops.layers.uv.verify()
    for v in bm.verts:
        v.co.z += (amp * math.sin(v.co.x * 38) * math.cos(v.co.y * 31) + amp * 0.6 * math.sin(v.co.x * 90 + v.co.y * 20)) * MM * (1 if v.co.z > h * MM * 0.5 else 0.3)
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x / (w * MM)) + 0.5, (l.vert.co.y / (d * MM)) + 0.5)
    bm.to_mesh(ob.data); bm.free(); plib._finish(ob, 50)
    return ob

def towel():
    reset(); parts = []
    tm = img_mat("Towel_Rust_Stripe", TX + "towel_rust.png", 0.95)
    for i in range(3):
        o = _wavy_slab(f"Fold{i}", 300 - i * 3, 210, 5.5, tm, amp=0.9)
        o.location = Vector((i * 1.5, i * 1.0, 5.2 * i)) * MM; o.rotation_euler.z = math.radians((i - 1) * 2.5); parts.append(o)
    return export("cafe_bar_towel", OUT, parts, extra={"note": "folded cotton bar towel, 300 x 210 x ~16 mm"})

def rags():
    reset(); parts = []
    cols = [("Rag_A", "#7E9AA6"), ("Rag_B", "#C9B88F"), ("Rag_C", "#6E7F5A")]
    for i, (n, c) in enumerate(cols):
        o = _wavy_slab(n, 250, 250, 3.2, hmat(n, c, 0.98), amp=0.6)
        o.location = Vector((random.uniform(-3, 3), random.uniform(-3, 3), 3.4 * i)) * MM; o.rotation_euler.z = math.radians(random.uniform(-12, 12)); parts.append(o)
    return export("cafe_wipe_cloths", OUT, parts, extra={"note": "three folded microfibre wipe cloths, 250 x 250 mm each folded once, ~10 mm stack"})

def sugar_jar():
    reset(); parts = []
    parts.append(lathe("Jar", [(0, 0), (40, 0), (47, 5), (48, 22), (48, 92), (44, 100), (44, 104), (43, 104), (43, 100), (46.5, 92), (46.5, 22), (45.5, 7), (0, 3)], glass(), seg=48))
    parts.append(lathe("Sugar", [(0, 3), (45, 5), (46, 20), (46, 78), (30, 81), (0, 82)], hmat("Sugar_Crystal", "#EFE9DA", 0.9), seg=40))
    parts.append(lathe("PourCap", [(0, 100), (44.5, 100), (45.5, 102), (45.5, 112), (40, 116), (24, 118), (0, 119)], steel(), seg=48))
    parts.append(box("PourFlap", (0, -30, 118.5), (22, 14, 2), steel(), bevel=0.6, rot=(-8, 0, 0)))
    return export("cafe_sugar_jar", OUT, parts, extra={"note": "glass sugar pourer, 96 mm across, 119 mm tall"})

def napkin_holder():
    reset(); parts = []
    st = steel()
    W, D, H = 130, 112, 138
    parts.append(slab("Base", rrect_pts(W, D, 8, 5), 0, 6, st, bevel=1))
    for sx in (-1, 1): parts.append(box("Side", (sx * (W / 2 - 1.5), 0, H / 2 + 3), (3, D, H - 6), st, bevel=1))
    parts.append(box("Back", (0, D / 2 - 1.5, H / 2 + 3), (W - 6, 3, H - 6), st, bevel=1))
    parts.append(box("FrontLip", (0, -D / 2 + 1.5, 24), (W - 6, 3, 36), st, bevel=1))
    nap = hmat("Napkin_White", "#D6D1C4", 0.95)
    parts.append(box("NapkinStack", (0, 0, (H - 8) / 2 + 6), (W - 14, D - 18, H - 14), nap, bevel=0.6))
    for k in range(7):  # layer lines at the top corner
        parts.append(box(f"Fold{k}", (0, -D / 2 + 12 + 0.01, 30 + k * 14), (W - 13, 0.6, 0.8), hmat("Napkin_Edge", "#D8D2C4", 0.95)))
    parts.append(box("Weight", (0, 0, H - 4), (W - 18, D - 26, 3), st, bevel=0.6))
    return export("cafe_napkin_holder", OUT, parts, extra={"note": "steel upright napkin holder 130 x 112 x 138 mm with a stack of napkins"})

def milk_pitcher():
    reset(); parts = []
    st = steel()
    parts.append(lathe("Pitcher", [(0, 0), (34, 0), (38, 2), (42, 40), (46, 78), (47, 96), (46, 97.5), (45, 96), (44.8, 78), (40.5, 40), (36, 3), (0, 3)], st, seg=48))
    # spout: pinched wedge at -Y side
    sp = [(-14, 0), (14, 0), (4, -22), (-4, -22)]
    parts.append(slab("Spout", [(-13, -41), (13, -41), (3, -62), (-3, -62)], 80, 98, st, bevel=0.8, taper=0.85))
    parts.append(torus_arc("Handle", (-40, 0, 62), 24, 4, 100, 262, st, seg=16, ring=8, rot=(0, 0, 0)))
    return export("cafe_milk_pitcher", OUT, parts, extra={"note": "stainless 12 oz milk pitcher, 94 mm across the body, ~98 mm tall"})

def tip_jar():
    reset(); parts = []
    parts.append(lathe("Jar", [(0, 0), (52, 0), (60, 6), (61, 30), (61, 150), (55, 160), (54, 168), (52, 168), (52, 160), (59, 150), (59.2, 30), (58, 8), (0, 4)], glass(), seg=48))
    parts.append(lathe("Lid", [(0, 168), (56, 168), (57, 170), (57, 178), (50, 181), (0, 182)], hmat("Lid_Gold", "#B9944A", 0.35, 1.0), seg=48))
    parts.append(box("Slot", (0, 0, 181.8), (50, 4, 0.8), hmat("Slot_Dark", "#101010", 0.9)))
    random.seed(3); cm = hmat("Coin_Copper", "#9A5B3B", 0.4, 1.0); cs = hmat("Coin_Silver", "#BDBEC0", 0.35, 1.0)
    for i in range(44):
        a = random.uniform(0, 6.28); rr = random.uniform(0, 44); z = 5.5 + (i // 11) * 2.2
        c = cyl(f"Coin{i}", (rr * math.cos(a), rr * math.sin(a), z), 10.5 if i % 3 else 12.1, 1.8, cs if i % 2 else cm, seg=14)
        c.rotation_euler = (math.radians(random.uniform(-8, 8)), math.radians(random.uniform(-8, 8)), 0); parts.append(c)
    bills = hmat("Bill_Green", "#7C9A7A", 0.85)
    for i in range(4):
        b = box(f"Bill{i}", (random.uniform(-14, 14), random.uniform(-14, 14), 16 + i * 3.4), (66, 40, 1.0), bills, rot=(0, 0, random.uniform(0, 180)))
        parts.append(b)
    return export("cafe_tip_jar", OUT, parts, extra={"note": "glass tip jar 122 mm across, 182 mm tall with slot lid, a few coins and bills inside (invented plain bills, no real design)"})

def stirrers():
    reset(); parts = []
    st = steel()
    parts.append(lathe("Cup", [(0, 0), (30, 0), (33, 3), (35, 80), (34, 82), (32, 80), (30.5, 5), (0, 4)], st, seg=36))
    wood = hmat("Stir_Wood", "#D3B684", 0.7)
    random.seed(5)
    for i in range(22):
        a = random.uniform(0, 6.28); rr = random.uniform(0, 22)
        o = box(f"Stick{i}", (rr * math.cos(a), rr * math.sin(a), 80), (5, 2, 140), wood, bevel=0.5, seg=1)
        o.rotation_euler = (math.radians(random.uniform(-9, 9)), math.radians(random.uniform(-9, 9)), math.radians(random.uniform(0, 90)))
        # pivot at bottom of stick: shift so the stick leans from the cup floor
        o.location = Vector((rr * math.cos(a), rr * math.sin(a), 6 + 70 * 0.99)) * MM; parts.append(o)
    return export("cafe_stir_sticks", OUT, parts, extra={"note": "steel cup 70 mm across, 82 mm tall, with 22 wooden stir sticks (140 mm)"})

def menu_card():
    reset(); parts = []
    base = img_mat("Menu_Card", TX + "menu_card.png", 0.7)
    wd = img_mat("Menu_Base", TX + "wood_light.png", 0.6)
    parts.append(box("Base", (0, 0, 8), (80, 40, 16), wd, bevel=2.5, seg=2))
    card = box("Card", (0, 0, 16 + 74 * 0.985), (105, 2.5, 148), base, bevel=0.4, seg=1, rot=(-8, 0, 0)); parts.append(card)
    for sx in (-1, 1): parts.append(box("Clip", (sx * 52.6, 2, 24), (1.5, 8, 18), hmat("Clip_Steel", "#B9BDC2", 0.3, 1.0), rot=(-8, 0, 0)))
    return export("cafe_menu_card", OUT, parts, extra={"note": "A6 menu card (105 x 148 mm) on a small wooden stand; plain words only, no logos"})

for fn in (cup_saucer, togo_cup, tray, towel, rags, sugar_jar, napkin_holder, milk_pitcher, tip_jar, stirrers, menu_card):
    fn()
