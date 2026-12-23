# Vehicle geometry for the Harbor End vehicle pack (imports veh_lib).
import bpy, bmesh, math, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from veh_lib import *

# ---------------------------------------------------------------- profile helpers
def profile_fn(keys):
    """keys: list of (z, y) from front (+z) to rear (-z) or vice versa; returns y(z) via monotone segments w/ smooth blend"""
    ks = sorted(keys)
    return lambda z: interp(ks, z)

def densify(zs, extra):
    zs = set(round(z, 4) for z in zs)
    for z in extra:
        zs.add(round(z, 4))
    return sorted(zs)

def stations(z0, z1, step, must=()):
    n = max(2, int(math.ceil((z1 - z0) / step)))
    zs = [z0 + (z1 - z0) * i / n for i in range(n + 1)]
    for m in must:
        if z0 < m < z1:
            zs.append(m)
    return sorted(set(round(z, 5) for z in zs))

# ---------------------------------------------------------------- car body
def body_ring(x_hw, yb, yt, belt, cabin, crown=0.025, rocker_in=0.06, yarch=None):
    """closed ring in x,y. cabin 0..1 = how much the upper body tucks in (greenhouse)."""
    hw = x_hw
    top_hw = hw * (1.0 - 0.20 * cabin) - 0.0
    shoulder = belt + (yt - belt) * 0.18
    pts_r = []
    # bottom centre -> right
    ylow = yb if yarch is None else max(yb, yarch)
    pts_r.append((0.0, yb))
    pts_r.append((hw * 0.62, yb))
    pts_r.append((hw - rocker_in, yb + 0.015))
    pts_r.append((hw - rocker_in * 0.3, ylow + 0.05))
    pts_r.append((hw, max(ylow + 0.13, yb + 0.13)))
    pts_r.append((hw * 1.0, belt - 0.02))
    pts_r.append((hw * 0.985, belt + 0.03))
    # greenhouse side (tumblehome)
    pts_r.append((hw * (1 - 0.08 * cabin) - 0.0, shoulder))
    pts_r.append((top_hw + 0.035, yt - 0.045 - 0.02 * cabin))
    pts_r.append((top_hw - 0.03, yt - 0.005))
    pts_r.append((top_hw * 0.55, yt + crown * 0.8))
    pts_r.append((0.0, yt + crown))
    ring = pts_r + [(-x, y) for x, y in reversed(pts_r[1:-1])]
    return ring

def build_car_body(mb, P, m="paint", seg_override=None):
    """P: dict of profile functions.
    P['top'](z), P['belt'](z), P['bot'](z), P['hw'](z), P['cabin'](z)
    """
    zf, zr = P["zf"], P["zr"]
    must = []
    for a in P["axles"]:
        for k in range(-6, 7):
            must.append(a + P["arch_r"] * k / 6.0)
    for z in P.get("must", []):
        must.append(z)
    zs = stations(zr + 0.001, zf - 0.001, P.get("step", 0.09), must)
    rings = []
    zlist = []
    for z in zs:
        yt = P["top"](z); yb = P["bot"](z); belt = min(P["belt"](z), yt - 0.06)
        hw = P["hw"](z); cab = P["cabin"](z)
        yarch = None
        for a in P["axles"]:
            dz = z - a
            if abs(dz) < P["arch_r"]:
                ya = P["wheel_r"] + 0.0 + math.sqrt(P["arch_r"] ** 2 - dz * dz) * 0.92
                yarch = ya if yarch is None else max(yarch, ya)
        rings.append([(x, y, z) for x, y in body_ring(hw, yb, yt, belt, cab, yarch=yarch)])
        zlist.append(z)
    # end caps: shrink rings at the very ends to round the nose/tail
    def shrunk(z, amt, dz):
        yt = P["top"](z); yb = P["bot"](z); belt = min(P["belt"](z), yt - 0.06)
        hw = P["hw"](z); cab = P["cabin"](z)
        ring = body_ring(hw, yb, yt, belt, cab)
        cy = (yt + yb) / 2
        return [(x * (1 - amt), cy + (y - cy) * (1 - amt * 0.8), z + dz) for x, y in ring]
    front = [shrunk(zf - 0.001, 0.10, 0.035), shrunk(zf - 0.001, 0.32, 0.06)]
    rear = [shrunk(zr + 0.001, 0.10, -0.035), shrunk(zr + 0.001, 0.32, -0.06)]
    allr = list(reversed(rear)) + rings + front
    mb.loft(allr, m, smooth=True)
    return zlist

def arch_liners(mb, P, track_outer):
    for a in P["axles"]:
        for sx in (-1, 1):
            r = P["arch_r"]
            seg = 14
            outer = []
            inner = []
            for i in range(seg + 1):
                t = math.pi * i / seg
                zz = a + math.cos(t) * r
                yy = P["wheel_r"] + math.sin(t) * r * 0.92
                outer.append((sx * (track_outer), yy, zz))
                inner.append((sx * (track_outer - 0.26), yy, zz))
            for i in range(seg):
                mb.panel([outer[i], outer[i + 1], inner[i + 1], inner[i]], "trim")
            # back wall
            mb.panel(inner + [(inner[-1][0], P["bot"](a) - 0.02, inner[-1][2]), (inner[0][0], P["bot"](a) - 0.02, inner[0][2])], "trim")
            # arch lip
            lip_o = [(sx * (P["hw"](a) + 0.012), yy, zz) for (_, yy, zz) in outer]
            lip_i = [(sx * (P["hw"](a) - 0.02), yy - 0.0, zz) for (_, yy, zz) in outer]
            for i in range(seg):
                mb.panel([lip_o[i], lip_o[i + 1], lip_i[i + 1], lip_i[i]], "trim")

# ---------------------------------------------------------------- glass
def glass_panel(mb, corners, m="glass", off=0.006, normal_hint=None):
    """corners: 4 points on body surface; offset outward slightly"""
    c = [Vector(p) for p in corners]
    n = (c[1] - c[0]).cross(c[3] - c[0]).normalized()
    if normal_hint is not None and n.dot(Vector(normal_hint)) < 0:
        n = -n
    mb.panel([tuple(p + n * off) for p in c], m)

def side_windows(mb, side, wins, hw_fn, belt_top_fn, m="glass_side"):
    """wins: list of (z_front, z_rear, y_bottom, y_top_front, y_top_rear) quads, drawn on side 'side' (+1/-1)."""
    for (zf, zr, yb, ytf, ytr) in wins:
        pts = []
        quad = [(zf, yb), (zr, yb), (zr, ytr), (zf, ytf)]
        for z, y in quad:
            x = side * (hw_fn(z, y) + 0.008)
            pts.append((x, y, z))
        mb.panel(pts, m)

# ---------------------------------------------------------------- wheels
def build_wheel(name, r, w, style="alloy", seg=28):
    mb = MB()
    hw = w / 2
    # tyre profile (x across, radius)
    prof = [(-hw, r * 0.62), (-hw, r * 0.90), (-hw * 0.92, r * 0.985), (-hw * 0.7, r), (hw * 0.7, r),
            (hw * 0.92, r * 0.985), (hw, r * 0.90), (hw, r * 0.62)]
    rings = []
    for (x, rr) in prof:
        rings.append([(x, rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg)) for i in range(seg)])
    mb.loft(rings, "rubber", close_start=False, close_end=False)
    # rim barrel + faces
    rr = r * 0.63
    for sx in (-1, 1):
        face_x = sx * hw * 0.80
        # sidewall inner ring to rim
        mb.loft([[(sx * hw, r * 0.62 * math.cos(2 * math.pi * i / seg), r * 0.62 * math.sin(2 * math.pi * i / seg)) for i in range(seg)],
                 [(face_x, rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg)) for i in range(seg)]],
                "rim_dark" if style != "steel" else "rim", close_start=False, close_end=False)
        # rim face disc (slightly dished)
        disc_x = face_x - sx * 0.012
        mb.loft([[(face_x, rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg)) for i in range(seg)],
                 [(disc_x, rr * 0.86 * math.cos(2 * math.pi * i / seg), rr * 0.86 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]],
                "rim_dark", close_start=False, close_end=False)
        mb.cyl((disc_x - sx * 0.004, 0, 0), rr * 0.86, 0.008, "x", "rim_dark", seg=seg)
        if style == "alloy":
            spokes = 5
            for k in range(spokes):
                a = 2 * math.pi * k / spokes + 0.3
                for da in (-0.13, 0.13):
                    pass
                c = (disc_x + sx * 0.012, math.cos(a) * rr * 0.45, math.sin(a) * rr * 0.45)
                rot = Matrix.Rotation(-a, 4, "X")
                mb.box(c, (0.022, rr * 0.78, rr * 0.20), "rim", rot=rot)
                # split spoke look
                c2 = (disc_x + sx * 0.013, math.cos(a) * rr * 0.62, math.sin(a) * rr * 0.62)
                mb.box(c2, (0.02, rr * 0.36, rr * 0.05), "rim_dark", rot=rot)
        elif style == "steel":
            for k in range(8):
                a = 2 * math.pi * k / 8
                mb.cyl((disc_x + sx * 0.006, math.cos(a) * rr * 0.55, math.sin(a) * rr * 0.55), rr * 0.12, 0.012, "x", "rim_dark", seg=10)
        else:  # steel bus wheel with hub
            for k in range(10):
                a = 2 * math.pi * k / 10
                mb.cyl((disc_x + sx * 0.006, math.cos(a) * rr * 0.62, math.sin(a) * rr * 0.62), rr * 0.07, 0.014, "x", "chrome", seg=8)
        mb.cyl((disc_x + sx * 0.02, 0, 0), rr * (0.30 if style == "alloy" else 0.36), 0.03, "x", "rim" if style != "steel" else "trim_grey", seg=16)
        if style == "alloy":
            for k in range(5):
                a = 2 * math.pi * k / 5 + 0.3
                mb.cyl((disc_x + sx * 0.036, math.cos(a) * rr * 0.19, math.sin(a) * rr * 0.19), 0.012, 0.012, "x", "rim_dark", seg=6)
    ob = mb.finish(name)
    return ob

def wheel_set(prefix, r, w, axles, track, style="alloy", names=("FL", "FR", "RL", "RR")):
    """axles: [front_z, rear_z]; track = half track (wheel centre x). returns list of objects."""
    obs = []
    pos = [(track, r, axles[0]), (-track, r, axles[0]), (track, r, axles[1]), (-track, r, axles[1])]
    # note: side +x is LEFT when facing +Z (right = forward x up = -X... check below)
    for nm, p in zip(names, pos):
        ob = build_wheel("Wheel_" + nm, r, w, style)
        ob.location = (p[0], -p[2], p[1])
        obs.append(ob)
    return obs

# ---------------------------------------------------------------- small parts
def mirror(mb, side, x, y, z, size=(0.10, 0.11, 0.20), m="paint"):
    mb.box((side * (x - 0.05), y - 0.03, z - 0.02), (0.10, 0.035, 0.04), "trim")
    mb.rbox((side * (x + size[0] * 0.45), y, z), size, 0.035, m, axis="z")
    mb.panel([(side * (x + size[0] * 0.45 - size[0] / 2 + 0.015), y - size[1] / 2 + 0.015, z - size[2] / 2 - 0.003),
              (side * (x + size[0] * 0.45 + size[0] / 2 - 0.015), y - size[1] / 2 + 0.015, z - size[2] / 2 - 0.003),
              (side * (x + size[0] * 0.45 + size[0] / 2 - 0.015), y + size[1] / 2 - 0.015, z - size[2] / 2 - 0.003),
              (side * (x + size[0] * 0.45 - size[0] / 2 + 0.015), y + size[1] / 2 - 0.015, z - size[2] / 2 - 0.003)], "chrome")

def plate(mb, z, y, front=True, m="plate_car", w=0.31, h=0.155):
    dz = 0.004 if front else -0.004
    pts = [(-w / 2, y - h / 2, z + dz), (w / 2, y - h / 2, z + dz), (w / 2, y + h / 2, z + dz), (-w / 2, y + h / 2, z + dz)]
    if not front:
        pts = [pts[1], pts[0], pts[3], pts[2]]
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mb.panel(pts, m, uvs)
    mb.box((0, y, z - dz * 0.5), (w + 0.02, h + 0.02, 0.006), "trim")
