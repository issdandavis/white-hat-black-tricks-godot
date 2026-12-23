"""SALTWATER DECKS - Harbor End skateboard shop (Graphy 2, Dec 16 2026; all original, kit textures ours / Poly Haven CC0).
  /workspace/gamedev/tools/blender/blender-5.3.0-linux-x64/blender -b -P skate_shop_build.py -- [ids...]
Reuses the world-kit props_build.py helpers (read-only). Conventions: metres, origin bottom-centre (ground contact),
front = Blender -Y (Godot +Z). Colliders '<id>_col*-convcolonly'. Modular props: origin bottom-centre, back against -Y wall? see note."""
import os, sys, math, random
TOOLS = "/workspace/college-hacker-game/art-work/world_kit/tools"
_src = open(os.path.join(TOOLS, "props_build.py")).read().split("\nBUILD = {")[0]
exec(compile(_src, "props_build.py", "exec"))
SHOP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(SHOP, "props"); TX = os.path.join(SHOP, "textures")
def tx(n, nor=False):
    d = dict(diff=os.path.join(TX, n))
    return d
def txn(base):
    d = dict(diff=os.path.join(TX, base + ".png"))
    if os.path.exists(os.path.join(TX, base + "_nrm.png")): d["nor"] = os.path.join(TX, base + "_nrm.png")
    return d
def bx(mb, x0, x1, y0, y1, z0, z1, mat, uv=1.0, skip_bottom=False, rot=None):
    box(mb, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, uv_scale=uv, skip_bottom=skip_bottom, rot=rot)
def cbox(name, x0, x1, y0, y1, z0, z1, rot_z=0.0):
    return collider_box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), rot_z)
def lens(name, hexc, s=5.0): return mat_pbr("lens_" + name + "_" + hexc.strip("#"), color=lin(hexc), roughness=0.25, emission=lin(hexc), emission_strength=s)

def mats():
    m = dict(
        clap_teal=mat_pbr("sk_clapboard_teal", **txn("clapboard_paint"), color=(0.42, 0.78, 0.74), roughness=0.78),
        clap_ochre=mat_pbr("sk_clapboard_ochre", **txn("clapboard_paint"), color=(1.0, 0.78, 0.42), roughness=0.8),
        cedar=mat_pbr("sk_weathered_cedar", **txn("weathered_cedar"), color=(1, 1, 1), roughness=0.84),
        cedar_warm=mat_pbr("sk_cedar_warm_interior", **txn("weathered_cedar"), color=(1.25, 1.08, 0.85), roughness=0.8),
        conc=mat_pbr("town_concrete_cast", **txn("concrete_cast"), color=(1, 1, 1), roughness=0.9),
        walk=mat_pbr("sk_sidewalk_concrete", **txn("sidewalk_concrete"), color=(1, 1, 1), roughness=0.88),
        asphalt=mat_pbr("sk_asphalt_patched", **txn("asphalt_patched"), color=(1, 1, 1), roughness=0.9),
        floor=mat_pbr("sk_floor_planks", diff=os.path.join(TX, "floor_planks.jpg"), color=(1.15, 1.0, 0.85), roughness=0.55),
        trim=mat_pbr("sk_trim_cream", color=lin("#E4DCC6"), roughness=0.55),
        teal=mat_pbr("sk_paint_teal_dark", color=lin("#14585A"), roughness=0.5),
        ochre=mat_pbr("sk_paint_ochre", color=lin("#D19A3E"), roughness=0.55),
        red=mat_pbr("sk_paint_red", color=lin("#B8422E"), roughness=0.5),
        door=mat_pbr("sk_door_teal", color=lin("#1B6466"), roughness=0.45),
        roof=mat_pbr("town_roof_membrane", color=lin("#2B2B2C"), roughness=0.85),
        steel=mat_pbr("town_steel_black", color=lin("#1E2022"), roughness=0.45, metallic=0.8),
        galv=mat_pbr("galvanized_steel", color=(0.56, 0.57, 0.57), roughness=0.42, metallic=0.85),
        chrome=mat_pbr("sk_chrome", color=(0.8, 0.8, 0.82), roughness=0.18, metallic=1.0),
        corr=mat_pbr("sk_awning_corrugated_teal", diff=os.path.join(TX, "awning_corrugated_teal.png"), color=(1, 1, 1), roughness=0.55, metallic=0.35),
        glass=mat_pbr("sk_glass_clear", color=(0.75, 0.85, 0.86), roughness=0.22, alpha=True),
        sign=mat_pbr("sk_sign_saltwater_decks", diff=os.path.join(TX, "sign_saltwater_decks.png"), color=(1, 1, 1), roughness=0.55),
        neon=mat_emit_tex("sk_sign_open_neon", os.path.join(TX, "sign_open_neon.png"), 2.5, 0.3),
        hours=mat_pbr("sk_poster_hours", diff=os.path.join(TX, "poster_hours.png"), color=(1, 1, 1), roughness=0.6),
        stick=mat_pbr("sk_stickers", diff=os.path.join(TX, "sticker_atlas.png"), color=(1, 1, 1), roughness=0.45, alpha=True),
        decks=mat_pbr("sk_deck_atlas", diff=os.path.join(TX, "deck_atlas.png"), color=(1, 1, 1), roughness=0.5),
        grip=mat_pbr("sk_grip_tape", diff=os.path.join(TX, "grip_tape.png"), color=(1, 1, 1), roughness=0.95),
        maple=mat_pbr("sk_maple_ply", color=lin("#C9A070"), roughness=0.55),
        note=mat_pbr("sk_note_goodbye", diff=os.path.join(TX, "note_goodbye.png"), color=(1, 1, 1), roughness=0.8),
        price=mat_pbr("sk_price_board", diff=os.path.join(TX, "price_board.png"), color=(1, 1, 1), roughness=0.7),
        wheel=mat_pbr("sk_wheel_urethane", color=lin("#E8E0C8"), roughness=0.45),
        wheel_teal=mat_pbr("sk_wheel_teal", color=lin("#3FA7A0"), roughness=0.4),
        wheel_org=mat_pbr("sk_wheel_orange", color=lin("#E07A2E"), roughness=0.4),
        jar=mat_pbr("sk_glass_jar", color=(0.8, 0.9, 0.9), roughness=0.05, alpha=True),
        sand=mat_pbr("sk_sandpaper", color=lin("#B98A4A"), roughness=0.95),
        brass=mat_pbr("sk_brass", color=lin("#C9A24A"), roughness=0.3, metallic=1.0),
        bench=mat_pbr("sk_bench_wood", **txn("weathered_cedar"), color=(1.1, 0.9, 0.7), roughness=0.75),
        rubber=mat_pbr("sk_rubber_mat", color=lin("#2A2A2C"), roughness=0.95),
        paper=mat_pbr("sk_paper", color=lin("#F2EBD8"), roughness=0.85),
    )
    for k in ("glass", "jar", "stick"):
        mm = m[k]
        try: mm.surface_render_method = "BLENDED"
        except Exception: pass
        mm.blend_method = "BLEND" if hasattr(mm, "blend_method") else None
    return m

def fix_glb_alpha(pid, names):
    import struct as _s
    path = os.path.join(OUT, pid + ".glb")
    with open(path, "rb") as f: data = f.read()
    jl = _s.unpack("<I", data[12:16])[0]; js = json.loads(data[20:20 + jl]); rest = data[20 + jl:]
    for m in js.get("materials", []):
        if m["name"] in names:
            m["alphaMode"] = "BLEND"; m["doubleSided"] = True
            pbr = m.setdefault("pbrMetallicRoughness", {}); c = pbr.get("baseColorFactor", [1, 1, 1, 1]); c[3] = names[m["name"]]; pbr["baseColorFactor"] = c
    nj = json.dumps(js, separators=(",", ":")).encode(); nj += b" " * ((-len(nj)) % 4)
    with open(path, "wb") as f:
        f.write(_s.pack("<III", 0x46546C67, 2, 20 + len(nj) + len(rest))); f.write(_s.pack("<II", len(nj), 0x4E4F534A)); f.write(nj); f.write(rest)

def set_alpha(m, a):
    b = m.node_tree.nodes["Principled BSDF"]; c = list(b.inputs["Base Color"].default_value); c[3] = a; b.inputs["Base Color"].default_value = c

# ------------------------------------------------------------------ skate deck geometry
L_DECK, W_DECK, TH = 0.80, 0.205, 0.011
def deck_outline(nu=28):
    pts = []
    for i in range(nu + 1):
        u = i / nu; x = (u - 0.5) * L_DECK
        e = abs(x) - (L_DECK / 2 - W_DECK / 2)
        half = W_DECK / 2 * (1 - e * e / (W_DECK / 2) ** 2) ** 0.5 if e > 0 else W_DECK / 2
        pts.append((x, max(half, 0.004)))
    return pts
def kick_z(x):
    k = max(0.0, abs(x) - 0.27) / (L_DECK / 2 - 0.27); return 0.05 * k ** 1.6
def atlas_uv(k, u, v):
    """deck atlas 4x2 cells; u along length 0..1, v across width 0..1"""
    c, r = k % 4, k // 4
    return ((c + 0.06 + 0.88 * v) / 4, 1 - (r + 0.03 + 0.94 * u) / 2)
def deck(mb, k, origin=(0, 0, 0), rot=None, graphic_up=True, grip_top=True):
    """skateboard deck: length along local X, width Y, thickness Z. origin = centre of deck bottom plane."""
    R = rot if rot is not None else Matrix.Identity(3); O = Vector(origin); out = deck_outline()
    P = lambda p: O + R @ Vector(p)
    N = lambda n: R @ Vector(n)
    top_mat = m_grip if grip_top else m_decks
    # top + bottom surfaces as strips
    for side in ("top", "bot"):
        for i in range(len(out) - 1):
            (x0, h0), (x1, h1) = out[i], out[i + 1]
            u0, u1 = i / (len(out) - 1), (i + 1) / (len(out) - 1)
            if side == "top":
                q = [(x0, -h0, kick_z(x0) + TH), (x1, -h1, kick_z(x1) + TH), (x1, h1, kick_z(x1) + TH), (x0, h0, kick_z(x0) + TH)]
                uvs = [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]; n = (0, 0, 1); mat = top_mat
            else:
                zb0, zb1 = kick_z(x0), kick_z(x1)
                q = [(x0, -h0, zb0), (x0, h0, zb0), (x1, h1, zb1), (x1, -h1, zb0)]
                uvs = [atlas_uv(k, u0, 0), atlas_uv(k, u0, 1), atlas_uv(k, u1, 1), atlas_uv(k, u1, 0)]; n = (0, 0, -1); mat = m_decks
            ids = [mb.vert(P(p), N(n)) for p in q]; mb.face(ids, uvs, mat)
    # rim
    ring = [(x, -h) for x, h in out] + [(x, h) for x, h in reversed(out)]
    for i in range(len(ring)):
        (x0, y0), (x1, y1) = ring[i], ring[(i + 1) % len(ring)]
        q = [(x0, y0, kick_z(x0)), (x1, y1, kick_z(x1)), (x1, y1, kick_z(x1) + TH), (x0, y0, kick_z(x0) + TH)]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; nn = Vector((mx, my, 0)); nn = nn.normalized() if nn.length > 1e-6 else Vector((1, 0, 0))
        ids = [mb.vert(P(p), N(nn)) for p in q]; mb.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)], m_maple)

def wheel(mb, c, axis, r, w, mat, seg=12):
    """cylinder along axis ('x' or 'y')"""
    c = Vector(c); a = Vector((1, 0, 0)) if axis == "x" else Vector((0, 1, 0))
    tube(mb, [c - a * w / 2, c + a * w / 2], [r, r], seg, mat, u_rep=1, v_len=1)
    for s in (-1, 1):
        cc = c + a * s * w / 2
        u = Vector((0, 1, 0)) if axis == "x" else Vector((1, 0, 0)); v = Vector((0, 0, 1))
        ids = [mb.vert(cc + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * r, a * s) for k in range(seg)]
        if s < 0: ids.reverse()
        mb.face(ids, [(0.5, 0.5)] * seg, mat)

def skateboard(mb, k, M, origin=(0, 0, 0), yaw=0.0, wheel_mat=None):
    R = Matrix.Rotation(yaw, 3, "Z"); O = Vector(origin)
    deck(mb, k, O + R @ Vector((0, 0, 0.062)), R)
    wm = wheel_mat or M["wheel"]
    for sx in (-0.215, 0.215):
        # truck: baseplate + hanger + axle
        bxr(mb, O, R, (sx, 0, 0.05), (0.09, 0.06, 0.012), M["steel"])
        tube(mb, [O + R @ Vector((sx, 0, 0.05)), O + R @ Vector((sx * 0.92, 0, 0.034))], [0.014, 0.012], 6, M["galv"])
        tube(mb, [O + R @ Vector((sx * 0.92, -0.15, 0.033)), O + R @ Vector((sx * 0.92, 0.15, 0.033))], [0.006, 0.006], 6, M["chrome"])
        for sy in (-0.125, 0.125):
            wheel(mb, O + R @ Vector((sx * 0.92, sy, 0.033)), "y" if abs(R[0][0] - math.cos(yaw)) < 2 else "y", 0.033, 0.036, wm)
def bxr(mb, O, R, c, size, mat, uv=1.0):
    cc = Vector(O) + R @ Vector(c)
    # rotated box: build via box() with rot about Z only
    yaw = math.atan2(R[1][0], R[0][0])
    box(mb, cc, size, mat, uv_scale=uv, rot=Matrix.Rotation(yaw, 3, "Z"))

def sticker(mb, M, c, n, size, cell, up=(0, 0, 1), roll=0.0):
    """sticker quad centred at c, facing normal n"""
    n = Vector(n).normalized(); up = Vector(up)
    if abs(n.dot(up)) > 0.95: up = Vector((0, 1, 0))
    r = up.cross(n).normalized(); u = n.cross(r).normalized()
    if roll: rr = r * math.cos(roll) + u * math.sin(roll); u = u * math.cos(roll) - r * math.sin(roll); r = rr
    c = Vector(c) + n * 0.003; h = size / 2
    q = [c - r * h - u * h, c + r * h - u * h, c + r * h + u * h, c - r * h + u * h]
    cx, cy = cell % 4, cell // 4
    uv = ((cx + 0.02) / 4, 1 - (cy + 0.98) / 4), ((cx + 0.98) / 4, 1 - (cy + 0.98) / 4), ((cx + 0.98) / 4, 1 - (cy + 0.02) / 4), ((cx + 0.02) / 4, 1 - (cy + 0.02) / 4)
    ids = [mb.vert(p, n) for p in q]; mb.face(ids, list(uv), M["stick"])

# ------------------------------------------------------------------ building
W, D, H, T = 10.0, 8.0, 4.3, 0.24
FL = 0.16          # interior floor top = sidewalk top
def skate_shop_building(pid="skate_shop_building"):
    global m_grip, m_decks, m_maple
    reset(); M = mats(); set_alpha(M["glass"], 0.10); set_alpha(M["jar"], 0.3)
    m_grip, m_decks, m_maple = M["grip"], M["decks"], M["maple"]
    mb = TMB(); F = -D / 2; B = D / 2; cols = []
    # street strip + sidewalk (curb on the street side, road side -Y)
    bx(mb, -7.5, 7.5, F - 7.0, F - 3.2, -0.25, 0.0, M["asphalt"], 4.0, True)
    bx(mb, -7.5, 7.5, F - 3.2, F, -0.25, FL, M["walk"], 2.0, True)
    bx(mb, -W / 2 - 0.3, W / 2 + 0.3, F, B + 0.3, -0.25, FL, M["conc"], 2.0, True)       # foundation slab
    bx(mb, -W / 2 + T, W / 2 - T, F + T, B - T, FL, FL + 0.01, M["floor"], 1.6)          # wood floor
    cbox(pid + "_col_ground", -7.5, 7.5, F - 7.0, F - 3.2, -0.25, 0.0)
    cbox(pid + "_col_sidewalk", -7.5, 7.5, F - 3.2, B + 0.3, -0.25, FL)
    # ---- walls
    # front wall segments: [-5,-4.0] teal pier | window [-4.0, 1.6] | pier [1.6, 2.1] | recess [2.1, 3.7] | pier [3.7, 5]
    WX0, WX1 = -4.0, 1.6; DX0, DX1 = 2.2, 3.6; RY = F + 0.8     # recess back plane
    SILL, HEAD = 0.62, 3.05; DH = 2.45
    def wall(x0, x1, y0, y1, z0, z1, mat, uv=2.0, col=True):
        bx(mb, x0, x1, y0, y1, z0, z1, mat, uv)
        if col: cols.append((x0, x1, y0, y1, min(z0, 0.0), z1))
    fw0, fw1 = F - T / 2, F + T / 2
    wall(-W / 2, WX0, fw0, fw1, FL, H, M["cedar"])
    wall(WX0, WX1, fw0, fw1, FL, SILL, M["clap_teal"])           # knee wall under window
    wall(WX0, WX1, fw0, fw1, HEAD, H, M["clap_teal"])
    cols.append((WX0, WX1, fw0, fw1, 0.0, HEAD))                   # glass is solid for walking
    wall(WX1, DX0 - 0.1, fw0, fw1, FL, H, M["clap_ochre"])
    wall(DX1 + 0.1, W / 2, fw0, fw1, FL, H, M["cedar"])
    wall(DX0 - 0.1, DX1 + 0.1, fw0, fw1, DH + 0.1, H, M["clap_ochre"])   # above door recess
    # recess side cheeks + back (door)
    for x0, x1 in ((DX0 - 0.1, DX0), (DX1, DX1 + 0.1)):
        bx(mb, x0, x1, F, RY, FL, DH + 0.1, M["cedar_warm"], 1.0)
    bx(mb, DX0, DX1, RY, RY + 0.06, FL, DH, M["door"], 1.0)
    cols.append((DX0 - 0.1, DX1 + 0.1, RY, RY + 0.1, 0.0, DH))       # closed door (swap for a door node later)
    bx(mb, DX0, DX1, F, RY, DH, DH + 0.1, M["cedar_warm"])           # recess ceiling
    bx(mb, DX0, DX1, F - 0.02, RY, FL - 0.01, FL + 0.005, M["rubber"])  # entry mat
    # door details: panel lines, brass handle, window lite, OPEN neon, trim
    bx(mb, DX0 + 0.15, DX1 - 0.15, RY - 0.012, RY, FL + 0.2, 1.05, M["teal"])
    bx(mb, DX0 + 0.15, DX1 - 0.15, RY - 0.012, RY, 1.3, DH - 0.2, M["teal"])
    bx(mb, DX0 + 0.25, DX1 - 0.25, RY - 0.02, RY - 0.012, 1.42, 2.12, M["glass"])
    bx(mb, DX1 - 0.22, DX1 - 0.16, RY - 0.08, RY - 0.01, 1.02, 1.22, M["brass"])
    wcard(mb, ((DX0 + DX1) / 2, RY - 0.025, 1.78), 0.5, 0.31, M["neon"], "-y")
    for x0, x1 in ((DX0 - 0.16, DX0 - 0.1), (DX1 + 0.1, DX1 + 0.16)):
        bx(mb, x0, x1, F - 0.03, F + 0.01, FL, DH + 0.16, M["trim"])
    bx(mb, DX0 - 0.16, DX1 + 0.16, F - 0.03, F + 0.01, DH + 0.1, DH + 0.16, M["trim"])
    # display window: glass + cream frame + mullions
    wz0, wz1 = SILL, HEAD
    quad_n(mb, (WX0, F, wz0), (WX1, F, wz0), (WX1, F, wz1), (WX0, F, wz1), M["glass"], n=(0, -1, 0))
    for x0, x1 in ((WX0 - 0.08, WX0 + 0.04), (WX1 - 0.04, WX1 + 0.08)):
        bx(mb, x0, x1, F - T / 2 - 0.04, F - T / 2 + 0.02, wz0 - 0.06, wz1 + 0.08, M["trim"])
    bx(mb, WX0 - 0.08, WX1 + 0.08, F - T / 2 - 0.05, F + 0.12, wz0 - 0.08, wz0, M["trim"])   # sill
    bx(mb, WX0 - 0.08, WX1 + 0.08, F - T / 2 - 0.04, F - T / 2 + 0.02, wz1, wz1 + 0.1, M["trim"])
    for mx in (-2.15, -0.25):
        bx(mb, mx - 0.035, mx + 0.035, F - 0.025, F + 0.025, wz0, wz1, M["trim"])
    # hours poster inside window (faces street), stuck on the glass lower corner
    wcard(mb, (WX1 - 0.55, F + 0.012, 1.25), 0.42, 0.52, M["hours"], "-y")
    # side + back walls: ochre clapboard sides with cedar corner boards; back = cedar
    for x0, x1, mat in ((-W / 2 - T / 2 + 0.0, -W / 2 + T / 2, M["clap_ochre"]), (W / 2 - T / 2, W / 2 + T / 2, M["clap_ochre"])):
        wall(x0, x1, F, B, FL, H, mat)
    wall(-W / 2, W / 2, B - T / 2, B + T / 2, FL, H, M["cedar"])
    for sx in (-1, 1):   # corner boards
        for yy in (F - T / 2 - 0.02, B + T / 2 + 0.02):
            bx(mb, sx * (W / 2 + T / 2) - 0.09, sx * (W / 2 + T / 2) + 0.09, yy - 0.0, yy, FL, H, M["trim"]) if False else None
        bx(mb, (W / 2 + T / 2 - 0.02) * sx - 0.0, (W / 2 + T / 2 + 0.02) * sx, F - 0.11, F + 0.11, FL, H, M["trim"])
        bx(mb, (W / 2 + T / 2 - 0.02) * sx, (W / 2 + T / 2 + 0.02) * sx, B - 0.11, B + 0.11, FL, H, M["trim"])
    # interior lining: warm cedar on back + side walls, below a teal chair rail? keep simple
    for (x0, x1, y0, y1) in ((-W / 2 + T / 2, -W / 2 + T / 2 + 0.015, F, B), (W / 2 - T / 2 - 0.015, W / 2 - T / 2, F, B), (-W / 2, W / 2, B - T / 2 - 0.015, B - T / 2)):
        bx(mb, x0, x1, y0, y1, FL, H, M["cedar_warm"], 1.2)
    # side windows (small, cream framed) on +X / -X
    for sx, face in ((-1, "-x"), (1, "+x")):
        xx = sx * (W / 2 + T / 2 + 0.012)
        for yc in (-0.6, 1.8):
            wcard(mb, (xx, yc, 2.25), 1.1, 1.3, M["glass"], face)
            for (a, b, z0, z1) in ((yc - 0.62, yc + 0.62, 2.9, 3.0), (yc - 0.62, yc + 0.62, 1.5, 1.6)):
                bx(mb, xx - 0.03, xx + 0.03, a, b, z0, z1, M["trim"])
            for a in (yc - 0.62, yc + 0.56):
                bx(mb, xx - 0.03, xx + 0.03, a, a + 0.06, 1.5, 3.0, M["trim"])
    # price board on the interior +X wall (Freya's prices), facing -X
    wcard(mb, (W / 2 - T / 2 - 0.03, 0.6, 2.15), 1.3, 0.98, M["price"], "-x")
    bx(mb, W / 2 - T / 2 - 0.025, W / 2 - T / 2 - 0.005, 0.6 - 0.7, 0.6 + 0.7, 2.15 - 0.54, 2.15 + 0.54, M["cedar"])
    # ceiling + roof + parapet
    bx(mb, -W / 2, W / 2, F, B, H, H + 0.18, M["cedar_warm"], 2.0)
    bx(mb, -W / 2 - T / 2, W / 2 + T / 2, F - T / 2, B + T / 2, H + 0.18, H + 0.3, M["roof"], 3.0)
    cbox(pid + "_col_roof", -W / 2, W / 2, F, B, H, H + 0.3)
    bx(mb, -W / 2 - T / 2 - 0.05, W / 2 + T / 2 + 0.05, F - T / 2 - 0.08, F + 0.1, H, H + 1.25, M["clap_teal"], 2.0)   # front parapet
    bx(mb, -W / 2 - T / 2 - 0.1, W / 2 + T / 2 + 0.1, F - T / 2 - 0.14, F + 0.12, H + 1.25, H + 1.36, M["trim"])
    for (x0, x1, y0, y1) in ((-W / 2 - T / 2, -W / 2 + 0.05, F, B + T / 2), (W / 2 - 0.05, W / 2 + T / 2, F, B + T / 2), (-W / 2, W / 2, B - 0.05, B + T / 2)):
        bx(mb, x0, x1, y0, y1, H + 0.3, H + 0.62, M["clap_ochre"], 2.0)
    # ---- hand-painted wooden sign on the parapet, with 2 warm gooseneck lamps above
    SX0, SX1 = -3.6, 3.6
    bx(mb, SX0 - 0.08, SX1 + 0.08, F - T / 2 - 0.2, F - T / 2 - 0.1, H + 0.1, H + 1.22, M["cedar"], 1.0)
    wcard(mb, ((SX0 + SX1) / 2, F - T / 2 - 0.205, H + 0.66), SX1 - SX0, (SX1 - SX0) / 4, M["sign"], "-y")
    for lx in (-2.2, 2.2):
        tube(mb, [Vector((lx, F - T / 2 - 0.2, H + 1.2)), Vector((lx, F - T / 2 - 0.55, H + 1.45)), Vector((lx, F - T / 2 - 0.75, H + 1.25))], [0.018, 0.018, 0.018], 6, M["steel"])
        cyl(mb, (lx, F - T / 2 - 0.75, H + 1.12), 0.17, 0.12, 12, M["teal"], top=True)
        disc(mb, (lx, F - T / 2 - 0.75, H + 1.115), 0.14, 12, lens("sk_signlamp", "#FFD2A0", 4.0), False)
    # ---- slanted corrugated awning over window + door
    AX0, AX1 = -4.3, 4.3; zt, proj, drop = 3.5, 1.55, 0.55
    ang = math.atan2(drop, proj); La = math.hypot(proj, drop)
    box(mb, ((AX0 + AX1) / 2, F - T / 2 - proj / 2, zt - drop / 2), (AX1 - AX0, La, 0.035), M["corr"], uv_scale=1.2, rot=Matrix.Rotation(ang, 3, "X"))
    # scalloped/straight valance
    bx(mb, AX0, AX1, F - T / 2 - proj - 0.02, F - T / 2 - proj + 0.015, zt - drop - 0.24, zt - drop, M["corr"], 1.2)
    for ax in (AX0 + 0.15, -1.2, 1.9, AX1 - 0.15):
        tube(mb, [Vector((ax, F - T / 2, zt - drop - 0.5)), Vector((ax, F - T / 2 - proj, zt - drop - 0.02))], [0.02, 0.02], 6, M["steel"])
        tube(mb, [Vector((ax, F - T / 2, zt - drop - 0.5)), Vector((ax, F - T / 2, zt))], [0.02, 0.02], 6, M["steel"])
    # awning underside warm strip lights (emissive) - glow at night
    for lx in (-2.6, 0.0, 2.8):
        bx(mb, lx - 0.45, lx + 0.45, F - 0.75, F - 0.65, zt - 0.36, zt - 0.32, lens("sk_awning", "#FFC890", 3.0))
    # ---- outside: practice curb + rail, bench, sticker-bombed lamppost, planter, spare board leaning
    # practice curb (low concrete) along sidewalk
    bx(mb, -4.4, -1.6, F - 2.6, F - 2.2, FL, FL + 0.32, M["conc"], 1.0)
    bx(mb, -4.4, -1.6, F - 2.62, F - 2.18, FL + 0.30, FL + 0.335, M["galv"], 1.0)   # steel coping edge
    cbox(pid + "_col_practice_curb", -4.4, -1.6, F - 2.62, F - 2.18, FL, FL + 0.335)
    # practice rail
    rx0, rx1 = -0.6, 2.2; ry = F - 2.4
    tube(mb, [Vector((rx0, ry, FL + 0.42)), Vector((rx1, ry, FL + 0.42))], [0.03, 0.03], 10, M["galv"])
    tube(mb, [Vector((rx0, ry, FL)), Vector((rx0 + 0.45, ry, FL + 0.42))], [0.028, 0.028], 8, M["galv"])
    for px in (rx0 + 0.6, rx1 - 0.15): tube(mb, [Vector((px, ry, FL)), Vector((px, ry, FL + 0.42))], [0.028, 0.028], 8, M["galv"])
    cbox(pid + "_col_practice_rail", rx0, rx1, ry - 0.05, ry + 0.05, FL, FL + 0.45)
    # bench (harbor style) facing the street, stickered
    bxx, byy = 4.6, F - 1.55
    for sy in (-0.2, 0.2): bx(mb, bxx - 0.95, bxx + 0.95, byy + sy - 0.07, byy + sy + 0.07, FL + 0.4, FL + 0.45, M["bench"], 1.0)
    for sz in (0.55, 0.72): bx(mb, bxx - 0.95, bxx + 0.95, byy + 0.2, byy + 0.26, FL + sz, FL + sz + 0.13, M["bench"], 1.0)
    for sx in (-0.8, 0.8):
        bx(mb, bxx + sx - 0.04, bxx + sx + 0.04, byy - 0.24, byy + 0.24, FL, FL + 0.4, M["steel"])
        bx(mb, bxx + sx - 0.04, bxx + sx + 0.04, byy + 0.2, byy + 0.26, FL + 0.4, FL + 0.85, M["steel"])
    cbox(pid + "_col_bench", bxx - 0.95, bxx + 0.95, byy - 0.27, byy + 0.27, FL, FL + 0.85)
    rs = random.Random(4)
    for i, (ox, oz, roll) in enumerate(((-0.6, 0.62, 0.2), (-0.25, 0.78, -0.15), (0.15, 0.6, 0.4), (0.55, 0.76, 0.1), (0.7, 0.58, -0.3))):
        sticker(mb, M, (bxx + ox, byy + 0.195, FL + oz), (0, -1, 0), 0.15, rs.randrange(16), roll=roll)
    # lamppost (street side of sidewalk) with stickers
    lx, ly = -5.9, F - 2.7
    cyl(mb, (lx, ly, 0.0), 0.2, 0.25, 12, M["steel"], top=True)
    tube(mb, [Vector((lx, ly, 0.2)), Vector((lx, ly, 4.4))], [0.075, 0.06], 12, M["steel"])
    tube(mb, [Vector((lx, ly, 4.4)), Vector((lx, ly + 0.9, 4.75)), Vector((lx, ly + 1.5, 4.7))], [0.05, 0.045, 0.04], 8, M["steel"])
    cyl(mb, (lx, ly + 1.5, 4.52), 0.2, 0.18, 12, M["steel"], top=True)
    disc(mb, (lx, ly + 1.5, 4.51), 0.17, 12, lens("sk_street", "#FFB060", 5.0), False)
    cbox(pid + "_col_lamppost", lx - 0.2, lx + 0.2, ly - 0.2, ly + 0.2, 0.0, 4.6)
    for i in range(14):
        a = rs.uniform(0, 2 * math.pi); z = rs.uniform(0.6, 2.6)
        n = Vector((math.cos(a), math.sin(a), 0)); c = Vector((lx, ly, z)) + n * 0.068
        sticker(mb, M, c, n, rs.uniform(0.1, 0.15), rs.randrange(16), roll=rs.uniform(-0.4, 0.4))
    # planter by the door
    px, py = 4.25, F - 0.65
    bx(mb, px - 0.32, px + 0.32, py - 0.32, py + 0.32, FL, FL + 0.55, M["cedar"], 0.8)
    bx(mb, px - 0.28, px + 0.28, py - 0.28, py + 0.28, FL + 0.55, FL + 0.58, M["cedar_warm"])
    cbox(pid + "_col_planter", px - 0.32, px + 0.32, py - 0.32, py + 0.32, FL, FL + 0.6)
    shrub = mat_pbr("sk_shrub", color=lin("#3E6234"), roughness=0.9)
    for k in range(7):
        a = k * 0.9; stone_ball(mb, (px + 0.16 * math.cos(a), py + 0.16 * math.sin(a), FL + 0.78 + 0.08 * (k % 3)), 0.2, shrub)
    # sandwich board on sidewalk
    sbx, sby = -5.0, F - 1.2
    for s in (-1, 1):
        box(mb, (sbx, sby + s * 0.2, FL + 0.5), (0.6, 0.03, 1.0), M["cedar"], rot=Matrix.Rotation(s * 0.18, 3, "X"))
    mb.done(pid)
    for i, c in enumerate(cols): cbox("%s_col_wall_%02d" % (pid, i), *c)
    # anchors (empties) for lights / gameplay
    anchor(pid + "_door", ((DX0 + DX1) / 2, F, FL))
    anchor(pid + "_sign_lamp_l", (-2.2, F - T / 2 - 0.75, H + 1.05)); anchor(pid + "_sign_lamp_r", (2.2, F - T / 2 - 0.75, H + 1.05))
    anchor(pid + "_street_lamp", (lx, ly + 1.5, 4.45))
    export(pid, {"footprint_m": [W + T, D + T], "height_m": H + 1.45, "front": "+Z", "sign": "SALTWATER DECKS (placeholder name)",
                 "door_godot": g_anchor(((DX0 + DX1) / 2, F, FL)), "door_width_m": DX1 - DX0,
                 "sidewalk_top_m": FL, "street_lamp_anchor_godot": g_anchor((lx, ly + 1.5, 4.45)),
                 "sign_lamp_anchors_godot": [g_anchor((-2.2, F - T / 2 - 0.75, H + 1.05)), g_anchor((2.2, F - T / 2 - 0.75, H + 1.05))]})

def stone_ball(mb, c, r, mat, seg=8):
    c = Vector(c); rings = []
    for j in range(1, seg // 2 + 1):
        pass
    # simple icosa-ish: use uv sphere
    lat = 5; lon = 8; grid = []
    for i in range(lat + 1):
        th = math.pi * i / lat; row = []
        for k in range(lon):
            ph = 2 * math.pi * k / lon; n = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            row.append(mb.vert(c + n * r * (1.0 + 0.12 * math.sin(k * 3 + i)), n))
        grid.append(row)
    for i in range(lat):
        for k in range(lon):
            a, b = grid[i][k], grid[i][(k + 1) % lon]; cc, d = grid[i + 1][(k + 1) % lon], grid[i + 1][k]
            mb.face([a, d, cc, b], [(0, 0)] * 4, mat)

# ------------------------------------------------------------------ modular interior props
# Prop convention: origin bottom-centre on the floor (wall-mounted items: origin at floor level under the mount,
# back face at local Y = 0, front faces Blender -Y / Godot +Z).
def deck_wall(mb, k, M, c, tilt_back=0.0, roll=0.0):
    """deck displayed vertically on a wall, graphic facing -Y. c = centre."""
    R = Matrix.Rotation(-math.pi / 2, 3, "X") @ Matrix.Rotation(math.pi / 2, 3, "Z")   # length -> vertical, graphic (-Z) -> -Y
    deck(mb, k, Vector(c), R)

def prop_deck_rack(pid="prop_deck_rack"):
    global m_grip, m_decks, m_maple
    reset(); M = mats(); m_grip, m_decks, m_maple = M["decks"], M["decks"], M["maple"]   # wall decks show graphics both sides
    mb = TMB(); RW = 3.8
    # back panel (pegboard-ish cedar) + frame
    bx(mb, -RW / 2, RW / 2, 0.0, 0.03, 0.55, 3.05, M["cedar_warm"], 1.0)
    for (x0, x1, z0, z1) in ((-RW / 2 - 0.05, -RW / 2, 0.5, 3.1), (RW / 2, RW / 2 + 0.05, 0.5, 3.1)):
        bx(mb, x0, x1, -0.02, 0.05, z0, z1, M["teal"])
    bx(mb, -RW / 2 - 0.05, RW / 2 + 0.05, -0.02, 0.05, 3.05, 3.12, M["teal"])
    # two rails per row with dowel pegs
    ks = [0, 1, 2, 3, 4, 5, 6, 7]
    for row, zc in enumerate((2.42, 1.32)):
        for dz in (-0.2, 0.2):
            bx(mb, -RW / 2, RW / 2, -0.05, 0.0, zc + dz - 0.025, zc + dz + 0.025, M["teal"], 1.0)
        for i in range(4):
            x = -1.42 + i * 0.95; k = ks[row * 4 + i]
            for dz in (-0.2, 0.2):
                for dx in (-0.07, 0.07):
                    tube(mb, [Vector((x + dx, -0.05, zc + dz)), Vector((x + dx, -0.17, zc + dz))], [0.012, 0.012], 6, M["bench"])
            deck_wall(mb, k, M, (x, -0.12, zc))
            # tiny name tag under each deck
            bx(mb, x - 0.16, x + 0.16, -0.012, 0.0, zc - 0.52, zc - 0.45, M["paper"])
    # header plank "NAME YOUR BOARD"
    bx(mb, -1.1, 1.1, -0.04, 0.0, 3.12, 3.34, M["ochre"])
    mb.done(pid)
    cbox(pid + "_col", -RW / 2 - 0.05, RW / 2 + 0.05, -0.2, 0.05, 0.5, 3.34)
    export(pid, {"mount": "wall, back at local -Z? see note", "width_m": RW + 0.1, "decks": 8})

def prop_workbench(pid="prop_freya_workbench"):
    global m_grip, m_decks, m_maple
    reset(); M = mats(); set_alpha(M["jar"], 0.3); m_grip, m_decks, m_maple = M["grip"], M["decks"], M["maple"]
    mb = TMB(); BW, BD, BH = 2.4, 0.8, 0.92
    bx(mb, -BW / 2, BW / 2, -BD / 2, BD / 2, BH - 0.07, BH, M["bench"], 1.0)            # top
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(mb, sx * (BW / 2 - 0.1) - 0.04, sx * (BW / 2 - 0.1) + 0.04, sy * (BD / 2 - 0.1) - 0.04, sy * (BD / 2 - 0.1) + 0.04, 0, BH - 0.07, M["cedar"])
    bx(mb, -BW / 2 + 0.1, BW / 2 - 0.1, -BD / 2 + 0.1, BD / 2 - 0.1, 0.22, 0.26, M["cedar"])   # lower shelf
    bx(mb, -BW / 2, BW / 2, BD / 2 - 0.03, BD / 2, BH, BH + 0.55, M["cedar_warm"])           # back board (pegboard)
    # vice on front-left edge
    bx(mb, -0.95, -0.7, -BD / 2 - 0.06, -BD / 2 + 0.08, BH - 0.12, BH + 0.1, M["teal"])
    bx(mb, -0.93, -0.72, -BD / 2 - 0.12, -BD / 2 - 0.06, BH - 0.02, BH + 0.1, M["teal"])
    tube(mb, [Vector((-0.825, -BD / 2 - 0.12, BH + 0.03)), Vector((-0.825, -BD / 2 - 0.26, BH + 0.03))], [0.012, 0.012], 6, M["chrome"])
    tube(mb, [Vector((-0.825, -BD / 2 - 0.26, BH - 0.05)), Vector((-0.825, -BD / 2 - 0.26, BH + 0.11))], [0.008, 0.008], 6, M["chrome"])
    # deck clamped in vice, standing on edge along X
    Rv = Matrix.Rotation(math.pi / 2, 3, "X")
    deck(mb, 5, Vector((-0.82, -BD / 2 + 0.0, BH + 0.12)), Rv)
    # sandpaper sheets + sanding block
    for i in range(3): bx(mb, -0.25 + i * 0.01, 0.05 + i * 0.01, -0.2, 0.08, BH + i * 0.002, BH + 0.002 + i * 0.002, M["sand"])
    bx(mb, 0.12, 0.3, -0.15, -0.03, BH, BH + 0.05, M["bench"])
    # grip tape roll (standing)
    cyl(mb, (0.55, 0.12, BH), 0.13, 0.23, 18, M["grip"], top=False)
    cyl(mb, (0.55, 0.12, BH), 0.05, 0.232, 12, M["maple"], top=True)
    disc(mb, (0.55, 0.12, BH + 0.231), 0.13, 18, M["grip"], True)
    # parts tray with spare trucks + wheels
    bx(mb, 0.78, 1.15, -0.28, 0.0, BH, BH + 0.05, M["red"])
    for i in range(2): bx(mb, 0.82 + i * 0.15, 0.92 + i * 0.15, -0.22, -0.08, BH + 0.05, BH + 0.09, M["galv"])
    for i in range(3): wheel(mb, (0.84 + i * 0.1, 0.2, BH + 0.018), "x", 0.033, 0.036, (M["wheel"], M["wheel_teal"], M["wheel_org"])[i])
    # retired board "Biscuit" lying flat + goodbye note + pencil
    Rflat = Matrix.Rotation(0.25, 3, "Z")
    deck(mb, 7, Vector((0.25, 0.05, BH + 0.002)) , Rflat)
    box(mb, (-0.05, -0.25, BH + 0.001), (0.16, 0.12, 0.002), M["note"], rot=Matrix.Rotation(-0.2, 3, "Z"))
    tube(mb, [Vector((-0.3, -0.3, BH + 0.004)), Vector((-0.18, -0.22, BH + 0.004))], [0.004, 0.004], 5, M["ochre"])
    # lower shelf: boxes of blanks + spare wheels
    bx(mb, -0.9, -0.3, -0.25, 0.25, 0.26, 0.56, M["cedar"]); bx(mb, -0.1, 0.5, -0.25, 0.25, 0.26, 0.46, M["ochre"])
    # tools hung on back board
    for i, x in enumerate((-0.9, -0.6, -0.3, 0.0)):
        bx(mb, x - 0.015, x + 0.015, BD / 2 - 0.05, BD / 2 - 0.03, BH + 0.15, BH + 0.45, M["steel"] if i % 2 else M["chrome"])
    mb.done(pid)
    cbox(pid + "_col", -BW / 2, BW / 2, -BD / 2 - 0.12, BD / 2, 0, BH + 0.55)
    anchor(pid + "_work_station", (0.0, -BD / 2 - 0.7, 0.0))
    export(pid, {"size_m": [BW, BD + 0.12, BH + 0.55], "work_station_godot": g_anchor((0.0, -BD / 2 - 0.7, 0.0)), "owner": "Freya Lindqvist"})

def prop_checkout(pid="prop_checkout_counter"):
    global m_grip, m_decks, m_maple
    reset(); M = mats(); set_alpha(M["jar"], 0.28); set_alpha(M["stick"], 1.0); m_grip, m_decks, m_maple = M["grip"], M["decks"], M["maple"]
    mb = TMB(); CW, CD, CH = 2.2, 0.7, 1.02
    bx(mb, -CW / 2, CW / 2, -CD / 2, CD / 2, 0.08, CH - 0.05, M["teal"], 1.2)
    bx(mb, -CW / 2 - 0.04, CW / 2 + 0.04, -CD / 2 - 0.04, CD / 2 + 0.04, CH - 0.05, CH, M["bench"], 1.0)
    bx(mb, -CW / 2, CW / 2, -CD / 2 - 0.02, -CD / 2, 0.0, 0.08, M["cedar"])
    # front panel cedar slats
    for i in range(7):
        x = -CW / 2 + 0.15 + i * 0.31; bx(mb, x - 0.13, x + 0.13, -CD / 2 - 0.015, -CD / 2, 0.12, CH - 0.08, M["cedar_warm"])
    # stickers on the customer side
    rs = random.Random(9)
    for i in range(9):
        sticker(mb, M, (rs.uniform(-CW / 2 + 0.15, CW / 2 - 0.15), -CD / 2 - 0.017, rs.uniform(0.25, CH - 0.2)), (0, -1, 0), 0.13, rs.randrange(16), roll=rs.uniform(-0.5, 0.5))
    # register
    bx(mb, -0.75, -0.35, -0.18, 0.2, CH, CH + 0.2, M["steel"]); bx(mb, -0.72, -0.38, 0.02, 0.2, CH + 0.2, CH + 0.42, M["steel"])
    bx(mb, -0.7, -0.4, 0.012, 0.022, CH + 0.24, CH + 0.38, lens("sk_register", "#9CFFC0", 1.2))
    for i in range(3):
        for j in range(3): bx(mb, -0.7 + j * 0.1, -0.63 + j * 0.1, -0.14 + i * 0.06, -0.1 + i * 0.06, CH + 0.2, CH + 0.21, M["trim"])
    # wheel/bearing display jar (glass cylinder) with wheels inside
    jx, jy = 0.15, 0.02
    cyl(mb, (jx, jy, CH), 0.14, 0.02, 18, M["chrome"], top=True)
    for i in range(5): wheel(mb, (jx + 0.03 * math.sin(i), jy, CH + 0.04 + i * 0.065), "x", 0.05, 0.05, (M["wheel"], M["wheel_teal"], M["wheel_org"])[i % 3])
    tube(mb, [Vector((jx, jy, CH + 0.02)), Vector((jx, jy, CH + 0.42))], [0.15, 0.15], 18, M["jar"])
    cyl(mb, (jx, jy, CH + 0.42), 0.155, 0.025, 18, M["chrome"], top=True)
    # sticker bin: shallow tray with sticker sheets
    bx(mb, 0.5, 1.02, -0.25, 0.22, CH, CH + 0.08, M["ochre"])
    rs2 = random.Random(3)
    for i in range(6):
        sticker(mb, M, (rs2.uniform(0.58, 0.95), rs2.uniform(-0.18, 0.15), CH + 0.081 + i * 0.001), (0, 0, 1), 0.12, rs2.randrange(16), roll=rs2.uniform(0, 3))
    # bell
    cyl(mb, (-0.05, -0.2, CH), 0.04, 0.015, 10, M["chrome"], top=True)
    mb.done(pid)
    cbox(pid + "_col", -CW / 2 - 0.04, CW / 2 + 0.04, -CD / 2 - 0.04, CD / 2 + 0.04, 0, CH)
    export(pid, {"size_m": [CW + 0.08, CD + 0.08, CH + 0.45]})

def prop_skateboard(pid="prop_skateboard"):
    global m_grip, m_decks, m_maple
    reset(); M = mats(); m_grip, m_decks, m_maple = M["grip"], M["decks"], M["maple"]
    mb = TMB(); skateboard(mb, 0, M); mb.done(pid)
    cbox(pid + "_col", -0.4, 0.4, -0.11, 0.11, 0, 0.12)
    export(pid, {"length_m": 0.8, "deck_graphic": "Gull Patrol", "note": "length along local X"})

def prop_spare_deck(pid="prop_spare_deck"):
    global m_grip, m_decks, m_maple
    reset(); M = mats(); m_grip, m_decks, m_maple = M["grip"], M["decks"], M["maple"]
    mb = TMB()
    # leaning against nothing: tilted 12 degrees back, tail on the floor; graphic faces -Y
    R = Matrix.Rotation(math.radians(-12), 3, "X") @ Matrix.Rotation(-math.pi / 2, 3, "X") @ Matrix.Rotation(math.pi / 2, 3, "Z")
    deck(mb, 6, Vector((0, 0.085, 0.395)), R)
    mb.done(pid)
    cbox(pid + "_col", -0.11, 0.11, -0.12, 0.1, 0, 0.8)
    export(pid, {"deck_graphic": "Ferry Wake", "pose": "standing, leaning 12 deg"})

BUILD = {"skate_shop_building": skate_shop_building, "prop_deck_rack": prop_deck_rack, "prop_freya_workbench": prop_workbench,
         "prop_checkout_counter": prop_checkout, "prop_skateboard": prop_skateboard, "prop_spare_deck": prop_spare_deck}
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for pid in (argv or list(BUILD)):
    BUILD[pid]()
    fix_glb_alpha(pid, {"sk_glass_clear": 0.10, "sk_glass_jar": 0.28})

