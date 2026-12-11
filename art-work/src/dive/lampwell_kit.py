"""Lampwell Threshold floor kit (Aethermoor floor 1). Ours; stone textures derived from CC0 Poly Haven scans.
blender -b --python lampwell_kit.py [-- piece ...]  -> art-work/dive/lampwell/<piece>.glb (+ lampwell_kit.blend, kit_stats.json)
Every glb: root node <piece> with children <piece>_LOD0, <piece>_LOD1 and (most) <piece>-colonly. Grid = 4 m; origin at floor
level (y=0 in Godot), piece centred on its 4 m cell unless noted. Units metres, +Z up in Blender = +Y in Godot, front = -Y (Godot +Z)."""
import bpy, bmesh, math, sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, dive_lib as L; importlib.reload(L)
from mathutils import Vector
OUT = L.ART + "/dive/lampwell"
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
L.reset()
M = dict(
    ashlar=L.mat_pbr("LW_Ashlar", "ashlar"),
    block=L.mat_pbr("LW_Block", "block"),
    paving=L.mat_pbr("LW_Paving", "paving"),
    bronze=L.mat_pbr("LW_Bronze", "bronze", rough=0.35, metal=1.0),
    electrum=L.mat_pbr("LW_Electrum", "electrum", rough=0.22, metal=1.0, emit="#E8D6A0", emit_strength=0.15),
    celadon=L.mat_pbr("LW_CeladonVein", color="#3EE0C4", rough=0.2, emit="#3EE0C4", emit_strength=0.6),
    water=L.mat_pbr("LW_PoolWater", color="#0B2E36", rough=0.08, metal=0.0),
    linen=L.mat_pbr("LW_Linen", "linen_teal", rough=0.8),
    lampglass=L.mat_pbr("LW_LampGlass", color="#F0E2B0", rough=0.15, emit="#E8D6A0", emit_strength=4.0),
)
STATS = {}
def finish(o, tile, seed, cyl_r=None, bev=0.012, seg=2):
    if cyl_r: L.uv_cyl(o, cyl_r, tile, seed)
    else: L.uv_box(o, tile, seed)
    if bev: L.bevel(o, bev, seg)
    else: L.sharp_by_angle(o, 40)
    L.apply_mods(o); return o
def colbox(root, name, c, s):
    bm = bmesh.new(); L.box(bm, c, s); o = L.obj_from_bm(bm, name, [], root); o.display_type = "WIRE"; return o
def piece(name, build):
    if ONLY and name not in ONLY: return
    root = L.empty(name)
    for lod in (0, 1):
        objs = build(lod, root)
        for o in objs: o.parent = root
        if len(objs) > 1:
            bpy.ops.object.select_all(action="DESELECT")
            for o in objs: o.select_set(True)
            bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
        objs[0].name = f"{name}_LOD{lod}"; objs[0].data.name = f"{name}_LOD{lod}"
    kids = {c.name: L.tris(c) for c in root.children if c.type == "MESH" and "colonly" not in c.name}
    STATS[name] = kids; print("PIECE", name, kids)
    L.export(root, f"{OUT}/{name}.glb")
# ---------------- pieces ----------------
def paving(lod, root):
    """4x4 m cell: 4 slabs 2x2 m, 0.25 thick, 6 mm joints, tiny height jitter (LOD1: one slab)."""
    bm = bmesh.new(); r = random.Random(3)
    if lod == 0:
        for i in range(2):
            for j in range(2):
                L.box(bm, (-1 + 2 * i, -1 + 2 * j, -0.125 + r.uniform(-0.003, 0.003)), (1.994, 1.994, 0.25))
    else: L.box(bm, (0, 0, -0.125), (4, 4, 0.25))
    o = L.obj_from_bm(bm, "p", [M["paving"]]); finish(o, 2.0, 1, bev=0.008 if lod == 0 else 0)
    if lod == 0: colbox(root, "lw_paving_4x4-colonly", (0, 0, -0.125), (4, 4, 0.25))
    return [o]
def wall(lod, root):
    """4 m wide, 4 m tall, 0.8 m deep ashlar wall: plinth course, body, coping with a bronze clamp strip. Centre on the cell edge line."""
    bm = bmesh.new()
    L.box(bm, (0, 0, 0.25), (4.0, 0.9, 0.5), 1)          # plinth (block)
    L.box(bm, (0, 0, 2.05), (4.0, 0.8, 3.1), 0)          # body (ashlar)
    L.box(bm, (0, 0, 3.8), (4.0, 0.95, 0.4), 1)          # coping
    if lod == 0:
        L.box(bm, (0, -0.476, 3.62), (4.0, 0.02, 0.06), 2)   # bronze strip front
        for x in (-1.5, -0.5, 0.5, 1.5): L.box(bm, (x, -0.48, 3.8), (0.12, 0.03, 0.22), 2)  # clamps
    o = L.obj_from_bm(bm, "w", [M["ashlar"], M["block"], M["bronze"]]); finish(o, 4.0, 2, bev=0.015 if lod == 0 else 0)
    if lod == 0: colbox(root, "lw_wall_4m-colonly", (0, 0, 2.0), (4.0, 0.95, 4.0))
    return [o]
def column(lod, root):
    """8.5 m column, 1.1 m shaft (slightly slender on purpose), 20 flutes, entasis; bronze base ring + electrum capital lip."""
    seg = 120 if lod == 0 else 24
    bm = bmesh.new()
    L.box(bm, (0, 0, 0.15), (1.5, 1.5, 0.3), 1)                                       # plinth
    L.cyl(bm, (0, 0, 0.3), 0.66, 0.6, 0.22, seg=48 if lod == 0 else 16, mat=2)         # bronze torus-ish base
    prof = (lambda a: 1 - 0.035 * (0.5 + 0.5 * math.cos(20 * a))) if lod == 0 else None
    # shaft in 3 stacked drums (entasis) so the silhouette swells a touch
    z = 0.52; rs = [0.55, 0.555, 0.53, 0.48]; hs = [2.4, 2.6, 2.4]
    for k in range(3):
        L.cyl(bm, (0, 0, z), rs[k], rs[k + 1], hs[k], seg=seg, mat=0, prof=prof); z += hs[k]
    L.cyl(bm, (0, 0, z), 0.5, 0.62, 0.32, seg=48 if lod == 0 else 16, mat=2); z += 0.32   # bronze capital bell
    L.cyl(bm, (0, 0, z), 0.66, 0.66, 0.06, seg=48 if lod == 0 else 16, mat=3); z += 0.06  # electrum lip
    L.box(bm, (0, 0, z + (8.5 - z) / 2), (1.4, 1.4, 8.5 - z), 1)                         # abacus to 8.5 m
    o = L.obj_from_bm(bm, "c", [M["block"], M["block"], M["bronze"], M["electrum"]]); finish(o, 3.0, 3, cyl_r=0.55, bev=0.01 if lod == 0 else 0)
    if lod == 0:
        bmc = bmesh.new(); L.cyl(bmc, (0, 0, 0), 0.6, 0.6, 8.5, seg=12); c = L.obj_from_bm(bmc, "lw_column_8_5m-convcolonly", [], root); c.display_type = "WIRE"
    return [o]
def beam(lod, root):
    """Entablature over two columns 8 m apart (centre of the span at x=0, sits on top of the 8.5 m abacus)."""
    bm = bmesh.new()
    L.box(bm, (0, 0, 8.5 + 0.45), (8.0 + 1.4, 1.2, 0.9), 0)       # architrave
    L.box(bm, (0, 0, 8.5 + 0.9 + 0.12), (8.0 + 1.7, 1.5, 0.24), 1)  # cornice
    if lod == 0:
        L.box(bm, (0, -0.605, 8.5 + 0.72), (9.4, 0.02, 0.08), 2)
        for x in (-3, -1, 1, 3): L.box(bm, (x, -0.61, 8.5 + 0.45), (0.14, 0.03, 0.5), 2)
    o = L.obj_from_bm(bm, "b", [M["ashlar"], M["block"], M["bronze"]]); finish(o, 4.0, 4, bev=0.015 if lod == 0 else 0)
    return [o]
def lamp(lod, root):
    """Bronze lamp bowl on a tripod (every 8 m along the colonnade). Bowl 0.9 m wide, glass at ~1.8 m. Put an OmniLight at the glass."""
    s = 1 if lod == 0 else 0
    bm = bmesh.new()
    for i in range(3):
        a = 2 * math.pi * i / 3
        base = Vector((0.45 * math.cos(a), 0.45 * math.sin(a), 0)); top = Vector((0.12 * math.cos(a), 0.12 * math.sin(a), 1.45))
        d = top - base; vs = L.cyl(bm, (0, 0, 0), 0.03, 0.025, d.length, seg=8 if s else 5, mat=0)
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
        for v in vs: v.co = base + rot @ v.co
    L.cyl(bm, (0, 0, 1.4), 0.12, 0.45, 0.28, seg=32 if s else 12, mat=0)   # bowl
    L.cyl(bm, (0, 0, 1.68), 0.46, 0.46, 0.03, seg=32 if s else 12, mat=1)  # electrum lip
    L.cyl(bm, (0, 0, 1.62), 0.16, 0.06, 0.32, seg=24 if s else 8, mat=2)   # still glass flame
    o = L.obj_from_bm(bm, "l", [M["bronze"], M["electrum"], M["lampglass"]]); finish(o, 1.0, 5, cyl_r=0.3, bev=0.004 if s else 0)
    return [o]
def arch(lod, root):
    """Bronze-clad threshold arch: opening 3.2 m wide x 5.0 m high (round top), piers 1.0 m, depth 1.2 m. Floor entry piece."""
    seg = 24 if lod == 0 else 8
    bm = bmesh.new(); W, H, P, D = 3.2, 5.0, 1.0, 1.2; R = W / 2; spring = H - R
    for sx in (-1, 1): L.box(bm, (sx * (R + P / 2), 0, (spring + 1.4) / 2), (P, D, spring + 1.4), 0)
    # voussoirs (stone ring) + bronze intrados
    for i in range(seg):
        a0 = math.pi * i / seg; a1 = math.pi * (i + 1) / seg
        quad = []
        for a in (a0, a1):
            for r_ in (R, R + P):
                quad.append((r_ * math.cos(a), spring + r_ * math.sin(a)))
        (x0, z0), (x1, z1), (x2, z2), (x3, z3) = quad
        vs = []
        for y in (-D / 2, D / 2):
            vs += [bm.verts.new((x0, y, z0)), bm.verts.new((x1, y, z1)), bm.verts.new((x3, y, z3)), bm.verts.new((x2, y, z2))]
        f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        for q in f:
            try: bm.faces.new([vs[k] for k in q]).material_index = 0
            except ValueError: pass
        # bronze strip on the intrados
        for y0, y1 in ((-D / 2 - 0.02, -D / 2 + 0.25), (D / 2 - 0.25, D / 2 + 0.02)):
            a, b = Vector((R * math.cos(a0), 0, spring + R * math.sin(a0))), Vector((R * math.cos(a1), 0, spring + R * math.sin(a1)))
            ia, ib = a * ((R - 0.04) / R), b * ((R - 0.04) / R)
            ia.z = spring + (a.z - spring) * (R - 0.04) / R; ib.z = spring + (b.z - spring) * (R - 0.04) / R
            ia.x = a.x * (R - 0.04) / R; ib.x = b.x * (R - 0.04) / R
            q = [bm.verts.new((p.x, y, p.z)) for p, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
            bm.faces.new(q).material_index = 1
            q2 = [bm.verts.new((p.x, y, p.z)) for p, y in ((ia, y0), (a, y0), (a, y1), (ia, y1))]
            try: bm.faces.new(q2).material_index = 1
            except ValueError: pass
    top = spring + R + P
    L.box(bm, (0, 0, top + 0.2), (W + 2 * P + 0.3, D + 0.2, 0.4), 0)    # lintel course
    L.box(bm, (0, -D / 2 - 0.06, spring + R + P / 2), (0.5, 0.14, P * 0.95), 2)  # electrum keystone face
    for sx in (-1, 1): L.box(bm, (sx * (R + P / 2), -D / 2 - 0.02, 0.6), (P + 0.04, 0.06, 1.2), 1)  # bronze pier skirts
    o = L.obj_from_bm(bm, "a", [M["block"], M["bronze"], M["electrum"]]); finish(o, 3.0, 6, bev=0.012 if lod == 0 else 0)
    bmesh.ops.remove_doubles if False else None
    if lod == 0:
        for sx in (-1, 1): colbox(root, f"lw_threshold_arch-colonly{'L' if sx < 0 else 'R'}", (sx * (R + P / 2), 0, 3.3), (P, D, 6.6))
    return [o]
def lampwell(lod, root):
    """The 16 m lamp-well: still pool r 7.4 m, ashlar coping r 7.4-8.0 (0.45 m high) with a bronze inlay ring + electrum lip,
    inner wall down to the water at -0.15, a submerged bronze lamp pedestal at the centre, celadon veins in the 22 m fight ring."""
    seg = 128 if lod == 0 else 40
    bm = bmesh.new()
    L.ring(bm, (0, 0, 0), 7.4, 8.0, 0.45, seg=seg, mat=0)                     # coping
    L.ring(bm, (0, 0, -0.6), 7.25, 7.4, 1.05, seg=seg, mat=0)                 # inner wall face (below coping)
    if lod == 0:
        L.ring(bm, (0, 0, 0.452), 7.62, 7.70, 0.012, seg=seg, mat=1)          # bronze inlay ring
        L.ring(bm, (0, 0, 0.452), 7.40, 7.46, 0.01, seg=seg, mat=2)           # electrum lip on the inner edge
        for k in range(8):                                                     # 8 radial celadon veins, r 8.2 -> 11
            a = 2 * math.pi * (k + 0.5) / 8
            for t0 in range(14):
                r0 = 8.2 + t0 * 0.2; r1 = r0 + 0.2; w = 0.035
                cw, sw = math.cos(a), math.sin(a)
                ps = [(r0 * cw - w * sw, r0 * sw + w * cw), (r1 * cw - w * sw, r1 * sw + w * cw), (r1 * cw + w * sw, r1 * sw - w * cw), (r0 * cw + w * sw, r0 * sw - w * cw)]
                bm.faces.new([bm.verts.new((x, y, 0.004)) for x, y in ps]).material_index = 3
        L.ring(bm, (0, 0, 0.003), 10.96, 11.04, 0.002, seg=seg, mat=3)        # fight-ring vein (22 m)
    L.cyl(bm, (0, 0, -0.6), 0.9, 0.7, 0.4, seg=32 if lod == 0 else 12, mat=1)  # submerged bronze pedestal
    L.cyl(bm, (0, 0, -0.2), 0.35, 0.18, 0.25, seg=24 if lod == 0 else 8, mat=4)  # lamp glass just under the surface
    o = L.obj_from_bm(bm, "lw", [M["block"], M["bronze"], M["electrum"], M["celadon"], M["lampglass"]]); finish(o, 3.0, 7, bev=0.01 if lod == 0 else 0)
    # paving surround: 24 x 24 m square (6 x 6 grid cells) with the r 8.0 hole, so the well drops into the 4 m grid
    bs = bmesh.new(); ns = seg; inner = []; outer = []
    for i in range(ns):
        a = 2 * math.pi * i / ns; c, s_ = math.cos(a), math.sin(a); k = 12.0 / max(abs(c), abs(s_))
        inner.append(bs.verts.new((7.98 * c, 7.98 * s_, 0))); outer.append(bs.verts.new((k * c, k * s_, 0)))
    mids = [bs.verts.new(((inner[i].co.x + outer[i].co.x) / 2, (inner[i].co.y + outer[i].co.y) / 2, 0)) for i in range(ns)]
    for i in range(ns):
        j = (i + 1) % ns
        bs.faces.new((inner[i], mids[i], mids[j], inner[j])); bs.faces.new((mids[i], outer[i], outer[j], mids[j]))
    # make the square corners exact
    for v in outer:
        v.co.x = max(-12, min(12, round(v.co.x, 4))); v.co.y = max(-12, min(12, round(v.co.y, 4)))
    so = L.obj_from_bm(bs, "sur", [M["paving"]]); L.uv_box(so, 2.0, 13)
    # water: separate mesh so it can take the pool shader in Godot
    bw = bmesh.new(); bmesh.ops.create_circle(bw, cap_ends=True, radius=7.26, segments=seg)
    for v in bw.verts: v.co.z = -0.15
    wo = L.obj_from_bm(bw, f"lw_lampwell_16m_water_LOD{lod}", [M["water"]], root); L.uv_box(wo, 16.0, 8)
    # pool floor (dark)
    bf = bmesh.new(); bmesh.ops.create_circle(bf, cap_ends=True, radius=7.26, segments=seg // 2)
    for v in bf.verts: v.co.z = -0.6
    fo = L.obj_from_bm(bf, "pf", [M["paving"]]); L.uv_box(fo, 3.0, 9)
    if lod == 0:
        bmc = bmesh.new(); L.ring(bmc, (0, 0, 0), 7.3, 8.0, 0.45, seg=24); c = L.obj_from_bm(bmc, "lw_lampwell_16m-colonly", [], root); c.display_type = "WIRE"
    return [o, fo, so]
def court_edge(lod, root):
    """Court edge, 4 m segment: paving lip, 1.0 m parapet with a recessed panel and bronze cap, and a 3-step plinth falling away
    outside (into the fog). Place with its inner face on the court boundary; outside is -Y (Godot +Z)."""
    bm = bmesh.new()
    L.box(bm, (0, 0.3, 0.06), (4.0, 0.6, 0.12), 1)                       # lip slab
    L.box(bm, (0, -0.2, 0.55), (4.0, 0.45, 1.0), 0)                     # parapet
    if lod == 0:
        L.box(bm, (0, 0.03, 0.55), (3.2, 0.02, 0.6), 1)                  # recessed panel face (block)
        L.box(bm, (0, -0.2, 1.075), (4.0, 0.52, 0.05), 2)                # bronze cap
        for x in (-1.6, 1.6): L.box(bm, (x, 0.04, 0.55), (0.1, 0.03, 0.8), 3)  # electrum studs
    for k in range(3):                                                    # plinth steps outside
        L.box(bm, (0, -0.42 - 0.45 * k - 0.225, 0.05 - 0.3 * (k + 1) / 2 - 0.15 * k), (4.0, 0.45, 0.3 * (k + 1)), 1)
    o = L.obj_from_bm(bm, "e", [M["ashlar"], M["block"], M["bronze"], M["electrum"]]); finish(o, 3.0, 10, bev=0.012 if lod == 0 else 0)
    if lod == 0: colbox(root, "lw_court_edge_4m-colonly", (0, -0.2, 0.55), (4.0, 0.45, 1.1))
    return [o]
def channel(lod, root):
    """Dry stepped channel, 4 m wide (x) x 4 m long (y): 0.8 m ledges at floor level, 0.4 m steps at -0.25, a 1.6 m bed at -0.5,
    celadon vein on the bed. Solid down to -0.6 so no gaps show the void."""
    bm = bmesh.new()
    for sx in (-1, 1):
        L.box(bm, (sx * 1.6, 0, -0.3), (0.8, 4.0, 0.6), 0)       # ledge, top 0
        L.box(bm, (sx * 1.0, 0, -0.425), (0.4, 4.0, 0.35), 0)    # step, top -0.25
    L.box(bm, (0, 0, -0.55), (1.6, 4.0, 0.1), 0)                 # bed, top -0.5
    if lod == 0:
        L.box(bm, (0, 0, -0.498), (0.07, 4.0, 0.004), 1)
    o = L.obj_from_bm(bm, "ch", [M["paving"], M["celadon"]]); finish(o, 2.0, 11, bev=0.01 if lod == 0 else 0)
    return [o]
def banner(lod, root):
    """Linen banner 1.2 x 4.0 m on a bronze rod; hangs from the beam (origin = rod centre)."""
    nx, ny = (10, 28) if lod == 0 else (2, 6)
    bm = bmesh.new(); vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = -0.6 + 1.2 * i / nx; z = -4.0 * j / ny
            y = 0.04 * math.sin(x * 9 + j * 0.3) * (j / ny) + 0.02 * math.sin(j * 0.9)
            if j == ny: z -= 0.25 * (1 - abs(x) / 0.6)    # pointed swallow tip
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i])).material_index = 0
    L.cyl(bm, (0, 0, 0), 0.025, 0.025, 1.4, seg=8 if lod == 0 else 4, mat=1)
    for v in bm.verts[-((8 if lod == 0 else 4) * 2 + 2):]: pass
    o = L.obj_from_bm(bm, "bn", [M["linen"], M["bronze"]])
    # rotate the rod horizontal: it was built vertical; fix rod verts (last cyl)
    L.uv_box(o, 1.2, 12)
    me = o.data
    rod = [p for p in me.polygons if p.material_index == 1]
    rv = {i for p in rod for i in p.vertices}
    for i in rv:
        v = me.vertices[i].co; v.x, v.z = v.z - 0.7, v.x
    me.update(); return [o]
for n, f in (("lw_paving_4x4", paving), ("lw_wall_4m", wall), ("lw_column_8_5m", column), ("lw_beam_8m", beam),
             ("lw_lamp_bowl", lamp), ("lw_threshold_arch", arch), ("lw_lampwell_16m", lampwell), ("lw_court_edge_4m", court_edge),
             ("lw_channel_4m", channel), ("lw_banner", banner)):
    piece(n, f)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/source/lampwell_kit.blend") if os.makedirs(f"{OUT}/source", exist_ok=True) is None else None
old = json.load(open(f"{OUT}/kit_stats.json")) if os.path.exists(f"{OUT}/kit_stats.json") else {}
old.update(STATS); json.dump(old, open(f"{OUT}/kit_stats.json", "w"), indent=1)
print("KIT DONE", json.dumps(STATS))
