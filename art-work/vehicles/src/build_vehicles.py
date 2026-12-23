# Builds the 5 Harbor End vehicles and exports .glb. Usage:
# blender -b --factory-startup -P build_vehicles.py [-- --preview]
import bpy, bmesh, math, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from veh_geom import *

STATS = {}

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_materials()

def side_x(P, z, y):
    """approx outer x of body at (z,y) for placing side details"""
    hw = P["hw"](z); yt = P["top"](z); belt = P["belt"](z); cab = P["cabin"](z)
    if y <= belt:
        return hw
    t = min(1.0, (y - belt) / max(0.05, yt - belt))
    return hw * (1 - (0.08 * cabin_t(t) + 0.12 * t) * cab) - 0.0 * t

def cabin_t(t):
    return min(1.0, t * 3)

def surf_point_top(P, x, z):
    return P["top"](z)

# --------------------------------------------------------- common car details
def windshield(mb, P, z_base, z_top, y_base, y_top, inset=0.10, m="glass"):
    # quad on the sloped front glass: compute x from cabin width
    def hw_at(z, y):
        return side_x(P, z, y) - 0.0
    pts = []
    for (x_s, z, y) in [(1, z_base, y_base), (-1, z_base, y_base), (-1, z_top, y_top), (1, z_top, y_top)]:
        hw = hw_at(z, y) - inset * (1 - abs(0)) 
        pts.append((x_s * hw * 0.93, y, z))
    # offset along slope normal (front-up)
    dz = z_top - z_base; dy = y_top - y_base
    n = Vector((0, -dz, dy)).normalized()
    if n.z < 0: n = -n
    mb.panel([tuple(Vector(p) + n * 0.008) for p in pts], m)

def rear_glass(mb, P, z_base, z_top, y_base, y_top, inset=0.10, m="glass"):
    pts = []
    for (x_s, z, y) in [(-1, z_base, y_base), (1, z_base, y_base), (1, z_top, y_top), (-1, z_top, y_top)]:
        hw = side_x(P, z, y)
        pts.append((x_s * hw * 0.93, y, z))
    dz = z_top - z_base; dy = y_top - y_base
    n = Vector((0, -dz, dy)).normalized()
    if n.z > 0: n = -n
    mb.panel([tuple(Vector(p) + n * 0.008) for p in pts], m)

def lamp(mb, c, s, m, r=0.03):
    mb.rbox(c, s, r, m, axis="z", n=3)

def car_lamps(mb, P, front, rear):
    """front: dict(z, y, x, w, h); rear similar"""
    for sx in (-1, 1):
        lamp(mb, (sx * front["x"], front["y"], front["z"]), (front["w"], front["h"], 0.05), "headlight", 0.035)
        # LED strip accent
        mb.box((sx * front["x"], front["y"] + front["h"] * 0.25, front["z"] + 0.028), (front["w"] * 0.8, 0.018, 0.006), "chrome")
        if front.get("ind"):
            lamp(mb, (sx * (front["x"] + front["w"] / 2 + 0.06), front["y"] - 0.0, front["z"] - 0.01), (0.09, front["h"] * 0.8, 0.045), "indicator", 0.02)
        lamp(mb, (sx * rear["x"], rear["y"], rear["z"]), (rear["w"], rear["h"], 0.05), "taillight", 0.03)
        mb.box((sx * rear["x"] + sx * rear["w"] * 0.0, rear["y"] - rear["h"] * 0.28, rear["z"] - 0.028), (rear["w"] * 0.45, rear["h"] * 0.28, 0.006), "reverse")

def bumpers(mb, P, fb, rb):
    zf = P["zf"]; zr = P["zr"]
    mb.rbox((0, fb["y"], zf + 0.03), (fb["w"], fb["h"], 0.16), 0.06, fb.get("m", "trim"), axis="y", n=4)
    mb.rbox((0, rb["y"], zr - 0.03), (rb["w"], rb["h"], 0.16), 0.06, rb.get("m", "trim"), axis="y", n=4)

def grille(mb, z, y, w, h, bars=4):
    mb.rbox((0, y, z), (w, h, 0.04), 0.03, "trim", axis="z")
    for i in range(bars):
        yy = y - h / 2 + h * (i + 0.5) / bars
        mb.box((0, yy, z + 0.022), (w * 0.94, 0.012, 0.006), "chrome")

def door_seams(mb, P, seams, handles):
    for (z, y0, y1) in seams:
        for sx in (-1, 1):
            x = sx * (P["hw"](z) + 0.004)
            mb.box((x, (y0 + y1) / 2, z), (0.006, y1 - y0, 0.012), "trim")
    for (z, y) in handles:
        for sx in (-1, 1):
            x = sx * (P["hw"](z) + 0.012)
            mb.rbox((x, y, z), (0.025, 0.035, 0.15), 0.01, "trim", axis="x")

def rocker_trim(mb, P, z0, z1, y, h=0.07):
    for sx in (-1, 1):
        zs = stations(z0, z1, 0.2)
        for a, b in zip(zs, zs[1:]):
            xa = sx * (P["hw"](a) + 0.003); xb = sx * (P["hw"](b) + 0.003)
            mb.panel([(xa, y, a), (xb, y, b), (xb, y + h, b), (xa, y + h, a)], "trim")

# ======================================================================= SEDAN
def sedan():
    L = 4.56; zf = L / 2; zr = -L / 2
    P = dict(
        zf=zf, zr=zr, axles=[1.34, -1.36], wheel_r=0.325, arch_r=0.41, step=0.08,
        top=profile_fn([(zf, 0.70), (2.12, 0.76), (1.55, 0.82), (0.98, 0.90), (0.30, 1.40), (-0.75, 1.43),
                        (-1.35, 1.36), (-1.75, 1.02), (-2.10, 0.97), (zr, 0.90)]),
        belt=profile_fn([(zf, 0.66), (1.0, 0.80), (0.3, 0.92), (-1.4, 0.94), (-2.0, 0.90), (zr, 0.84)]),
        bot=profile_fn([(zf, 0.30), (1.9, 0.27), (-1.9, 0.27), (zr, 0.31)]),
        hw=profile_fn([(zf, 0.80), (2.1, 0.86), (1.3, 0.895), (0.0, 0.905), (-1.4, 0.895), (-2.1, 0.86), (zr, 0.80)]),
        cabin=profile_fn([(zf, 0.0), (0.98, 0.0), (0.55, 0.8), (0.25, 1.0), (-1.2, 1.0), (-1.55, 0.6), (-1.78, 0.0), (zr, 0.0)]),
    )
    mb = MB()
    build_car_body(mb, P)
    arch_liners(mb, P, 0.80)
    # glass
    windshield(mb, P, 0.96, 0.30, 0.905, 1.385)
    rear_glass(mb, P, -1.73, -1.33, 1.035, 1.35)
    wins = [(0.22, -0.42, 0.965, 1.345, 1.355), (-0.50, -1.22, 0.965, 1.355, 1.31)]
    for sx in (-1, 1):
        side_windows(mb, sx, wins, lambda z, y: side_x(P, z, y), None)
        # quarter glass behind rear door
        side_windows(mb, sx, [(-1.27, -1.50, 0.975, 1.30, 1.20)], lambda z, y: side_x(P, z, y), None)
        # B pillar
        x = sx * (side_x(P, -0.46, 1.15) + 0.004)
        mb.panel([(x, 0.95, -0.42), (x, 0.95, -0.50), (x, 1.37, -0.50), (x, 1.37, -0.42)], "trim")
    car_lamps(mb, P, dict(z=zf + 0.035, y=0.66, x=0.60, w=0.40, h=0.15, ind=True),
              dict(z=zr - 0.03, y=0.86, x=0.62, w=0.36, h=0.17))
    bumpers(mb, P, dict(y=0.42, w=1.66, h=0.22), dict(y=0.44, w=1.66, h=0.22))
    grille(mb, zf + 0.035, 0.64, 0.62, 0.17, 3)
    for sx in (-1, 1):
        mirror(mb, sx, P["hw"](0.72), 1.00, 0.72)
    door_seams(mb, P, [(0.62, 0.36, 0.93), (-0.46, 0.34, 1.37), (-1.25, 0.34, 0.94)], [(0.05, 0.86), (-0.98, 0.87)])
    plate(mb, zf + 0.115, 0.43, True)
    plate(mb, zr - 0.115, 0.62, False)
    # slight weathering: faded roof panel? skip; add mud flaps suggestion none
    body = mb.finish("Body")
    wheels = wheel_set("sedan", 0.325, 0.215, P["axles"], 0.775, "steel")
    return body, wheels, P, dict(length=L, width=1.81, height=1.455)

# ======================================================================= WAGON
def wagon():
    L = 4.62; zf = L / 2; zr = -L / 2
    P = dict(
        zf=zf, zr=zr, axles=[1.33, -1.33], wheel_r=0.325, arch_r=0.41, step=0.08,
        top=profile_fn([(zf, 0.70), (2.16, 0.76), (1.55, 0.83), (0.98, 0.92), (0.32, 1.45), (-0.4, 1.50),
                        (-1.6, 1.50), (-2.05, 1.47), (-2.22, 1.36), (zr, 1.12)]),
        belt=profile_fn([(zf, 0.66), (1.0, 0.82), (0.3, 0.95), (-1.8, 0.97), (zr, 0.94)]),
        bot=profile_fn([(zf, 0.30), (1.9, 0.26), (-1.9, 0.26), (zr, 0.32)]),
        hw=profile_fn([(zf, 0.81), (2.1, 0.87), (1.3, 0.905), (0.0, 0.91), (-1.4, 0.905), (-2.15, 0.88), (zr, 0.83)]),
        cabin=profile_fn([(zf, 0.0), (0.98, 0.0), (0.55, 0.8), (0.25, 1.0), (-2.0, 1.0), (-2.2, 0.9), (zr, 0.7)]),
    )
    mb = MB()
    build_car_body(mb, P)
    arch_liners(mb, P, 0.80)
    windshield(mb, P, 0.96, 0.32, 0.925, 1.43)
    rear_glass(mb, P, -2.30, -2.17, 1.20, 1.42)
    wins = [(0.24, -0.44, 0.985, 1.395, 1.41), (-0.52, -1.30, 0.985, 1.41, 1.41), (-1.38, -2.02, 0.995, 1.41, 1.38)]
    for sx in (-1, 1):
        side_windows(mb, sx, wins, lambda z, y: side_x(P, z, y), None)
        for zp in (-0.48, -1.34):
            x = sx * (side_x(P, zp, 1.2) + 0.004)
            mb.panel([(x, 0.97, zp + 0.04), (x, 0.97, zp - 0.04), (x, 1.42, zp - 0.04), (x, 1.42, zp + 0.04)], "trim")
    car_lamps(mb, P, dict(z=zf + 0.035, y=0.67, x=0.61, w=0.40, h=0.15, ind=True),
              dict(z=zr - 0.035, y=1.02, x=0.70, w=0.20, h=0.42))
    bumpers(mb, P, dict(y=0.42, w=1.68, h=0.24, m="trim"), dict(y=0.44, w=1.68, h=0.24, m="trim"))
    # lower cladding (PNW outdoorsy)
    rocker_trim(mb, P, -1.95, 1.95, 0.28, 0.10)
    grille(mb, zf + 0.035, 0.64, 0.66, 0.18, 3)
    for sx in (-1, 1):
        mirror(mb, sx, P["hw"](0.72), 1.02, 0.72)
    door_seams(mb, P, [(0.62, 0.38, 0.96), (-0.48, 0.34, 1.42), (-1.34, 0.34, 0.97)], [(0.05, 0.89), (-1.02, 0.90)])
    # roof rack
    for sx in (-1, 1):
        x = sx * 0.58
        mb.tube([(x, 1.55, 0.05), (x, 1.575, -0.2), (x, 1.575, -1.8), (x, 1.55, -2.0)], 0.022, "rack")
        for z in (-0.1, -1.9):
            mb.box((x, 1.525, z), (0.05, 0.05, 0.08), "rack")
    for z in (-0.35, -1.65):
        mb.rbox((0, 1.565, z), (1.26, 0.03, 0.07), 0.012, "rack", axis="y")
    plate(mb, zf + 0.115, 0.43, True)
    plate(mb, zr - 0.115, 0.66, False)
    body = mb.finish("Body")
    wheels = wheel_set("wagon", 0.325, 0.225, P["axles"], 0.78, "alloy")
    return body, wheels, P, dict(length=L + 0.1, width=1.82, height=1.59)

# ======================================================================= PICKUP
def pickup():
    L = 5.30; zf = L / 2; zr = -L / 2
    # cab from z 1.05 to -0.75, bed behind
    P = dict(
        zf=zf, zr=zr, axles=[1.62, -1.60], wheel_r=0.39, arch_r=0.49, step=0.09,
        top=profile_fn([(zf, 0.86), (2.50, 0.93), (1.70, 1.02), (1.08, 1.08), (0.62, 1.78), (-0.55, 1.82),
                        (-0.78, 1.74), (-0.80, 1.30), (-2.50, 1.30), (zr, 1.26)]),
        belt=profile_fn([(zf, 0.80), (1.1, 1.00), (-0.8, 1.02), (zr, 1.0)]),
        bot=profile_fn([(zf, 0.40), (2.2, 0.36), (-2.2, 0.36), (zr, 0.42)]),
        hw=profile_fn([(zf, 0.88), (2.45, 0.95), (1.6, 0.975), (0.0, 0.98), (-1.6, 0.975), (-2.5, 0.95), (zr, 0.90)]),
        cabin=profile_fn([(zf, 0.0), (1.08, 0.0), (0.8, 0.8), (0.55, 1.0), (-0.6, 1.0), (-0.8, 0.6), (-0.82, 0.0), (zr, 0.0)]),
    )
    mb = MB()
    build_car_body(mb, P)
    arch_liners(mb, P, 0.86)
    windshield(mb, P, 1.06, 0.62, 1.09, 1.76)
    rear_glass(mb, P, -0.80, -0.70, 1.40, 1.72)
    for sx in (-1, 1):
        side_windows(mb, sx, [(0.52, -0.62, 1.12, 1.70, 1.71)], lambda z, y: side_x(P, z, y), None)
    # bed: open cavity
    bw = 0.80
    floor_y = 0.86
    mb.box((0, floor_y, -1.68), (bw * 2, 0.04, 1.86), "bed_liner")
    for sx in (-1, 1):
        mb.box((sx * (bw - 0.02), (floor_y + 1.30) / 2, -1.68), (0.05, 1.30 - floor_y, 1.86), "bed_liner")
    mb.box((0, (floor_y + 1.30) / 2, -0.80), (bw * 2, 1.30 - floor_y, 0.05), "bed_liner")
    # bed floor ribs
    for x in (-0.5, -0.25, 0, 0.25, 0.5):
        mb.box((x, floor_y + 0.03, -1.68), (0.05, 0.015, 1.80), "trim_grey")
    # tailgate (separate look, closed) with seam
    mb.box((0, (floor_y + 1.30) / 2, -2.60), (bw * 2, 1.30 - floor_y, 0.05), "bed_liner")
    for sx in (-1, 1):
        mb.box((sx * (P["hw"](zr) + 0.003), 1.12, zr + 0.03), (0.006, 0.40, 0.012), "trim")
    mb.rbox((0, 1.22, zr - 0.035), (0.22, 0.05, 0.03), 0.01, "trim", axis="z")
    # bed rail caps
    for sx in (-1, 1):
        mb.box((sx * 0.89, 1.315, -1.70), (0.20, 0.03, 1.92), "trim")
    car_lamps(mb, P, dict(z=zf + 0.035, y=0.80, x=0.66, w=0.42, h=0.20, ind=True),
              dict(z=zr - 0.035, y=1.02, x=0.82, w=0.16, h=0.40))
    bumpers(mb, P, dict(y=0.52, w=1.86, h=0.20, m="chrome"), dict(y=0.52, w=1.86, h=0.18, m="chrome"))
    grille(mb, zf + 0.035, 0.82, 0.74, 0.26, 4)
    for sx in (-1, 1):
        mirror(mb, sx, P["hw"](0.86), 1.20, 0.86, size=(0.12, 0.20, 0.16))
    door_seams(mb, P, [(0.60, 0.50, 1.02), (-0.66, 0.50, 1.02)], [(0.10, 0.95)])
    plate(mb, zf + 0.115, 0.53, True)
    plate(mb, zr - 0.06, 0.80, False)
    body = mb.finish("Body")
    wheels = wheel_set("pickup", 0.39, 0.26, P["axles"], 0.84, "steel")
    return body, wheels, P, dict(length=L + 0.1, width=1.96, height=1.85)

# ======================================================================= VAN
def van():
    L = 5.55; zf = L / 2; zr = -L / 2
    P = dict(
        zf=zf, zr=zr, axles=[1.76, -1.62], wheel_r=0.365, arch_r=0.46, step=0.09,
        top=profile_fn([(zf, 0.92), (2.66, 1.02), (2.30, 1.30), (1.80, 2.10), (1.30, 2.42), (0.6, 2.50),
                        (-1.8, 2.52), (-2.55, 2.50), (zr, 2.40)]),
        belt=profile_fn([(zf, 0.86), (2.2, 1.10), (1.4, 1.25), (-2.5, 1.25), (zr, 1.22)]),
        bot=profile_fn([(zf, 0.38), (2.3, 0.34), (-2.3, 0.34), (zr, 0.40)]),
        hw=profile_fn([(zf, 0.92), (2.55, 1.00), (1.7, 1.045), (0.0, 1.05), (-1.7, 1.045), (-2.6, 1.02), (zr, 0.96)]),
        cabin=profile_fn([(zf, 0.0), (2.3, 0.1), (1.75, 0.7), (1.3, 1.0), (-2.5, 1.0), (zr, 0.9)]),
    )
    mb = MB()
    build_car_body(mb, P)
    arch_liners(mb, P, 0.92)
    windshield(mb, P, 2.26, 1.72, 1.36, 2.12)
    for sx in (-1, 1):
        side_windows(mb, sx, [(1.62, 0.70, 1.36, 2.12, 2.22)], lambda z, y: side_x(P, z, y), None)
    # sliding door seam + rear cargo door seams
    for sx in (-1, 1):
        for z in (0.60, -0.95):
            x = sx * (P["hw"](z) + 0.004)
            mb.box((x, 1.30, z), (0.006, 1.85, 0.012), "trim")
        # sliding rail
        x = sx * (side_x(P, -0.2, 1.30) + 0.006)
        mb.box((x, 1.30, -1.25), (0.012, 0.025, 1.7), "trim")
        # logo
        z0, z1 = -0.85, 0.50
        y0, y1 = 1.42, 1.76
        pts = [(sx * (P["hw"](z0) + 0.01), y0, z0), (sx * (P["hw"](z1) + 0.01), y0, z1),
               (sx * (P["hw"](z1) + 0.01), y1, z1), (sx * (P["hw"](z0) + 0.01), y1, z0)]
        if sx > 0:
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        else:
            pts = [pts[1], pts[0], pts[3], pts[2]]
            uvs = [(1, 0), (0, 0), (0, 1), (1, 1)]
        mb.panel(pts, "van_logo", uvs)
    # rear doors split
    mb.box((0, 1.45, zr - 0.035), (0.012, 1.9, 0.006), "trim")
    for sx in (-1, 1):
        mb.panel([(sx * 0.12, 1.50, zr - 0.04), (sx * 0.80, 1.50, zr - 0.04), (sx * 0.80, 2.20, zr - 0.04), (sx * 0.12, 2.20, zr - 0.04)], "glass_side")
    car_lamps(mb, P, dict(z=zf + 0.03, y=0.86, x=0.68, w=0.40, h=0.20, ind=True),
              dict(z=zr - 0.035, y=1.05, x=0.86, w=0.16, h=0.46))
    bumpers(mb, P, dict(y=0.50, w=1.94, h=0.24), dict(y=0.52, w=1.94, h=0.22))
    grille(mb, zf + 0.035, 0.86, 0.78, 0.22, 3)
    for sx in (-1, 1):
        mirror(mb, sx, P["hw"](1.95), 1.55, 1.95, size=(0.12, 0.26, 0.14))
    plate(mb, zf + 0.115, 0.52, True)
    plate(mb, zr - 0.06, 0.66, False)
    body = mb.finish("Body")
    wheels = wheel_set("van", 0.365, 0.235, P["axles"], 0.90, "steel")
    return body, wheels, P, dict(length=L + 0.1, width=2.10, height=2.55)

# ======================================================================= BUS
def bus():
    """Authored +X forward (matches placeholder bus node). Built +Z forward then rotated."""
    L = 9.10; zf = L / 2; zr = -L / 2
    P = dict(
        zf=zf, zr=zr, axles=[2.85, -2.55], wheel_r=0.47, arch_r=0.60, step=0.12,
        top=profile_fn([(zf, 1.05), (4.45, 1.30), (4.30, 2.30), (4.05, 2.95), (3.60, 3.12), (2.8, 3.16),
                        (-3.6, 3.16), (-4.15, 3.10), (-4.45, 2.85), (zr, 2.40)]),
        belt=profile_fn([(zf, 0.95), (4.0, 1.10), (-4.3, 1.10), (zr, 1.05)]),
        bot=profile_fn([(zf, 0.36), (4.2, 0.34), (-4.2, 0.34), (zr, 0.38)]),
        hw=profile_fn([(zf, 1.12), (4.4, 1.22), (3.8, 1.27), (0.0, 1.28), (-3.8, 1.27), (-4.4, 1.22), (zr, 1.14)]),
        cabin=profile_fn([(zf, 0.5), (4.2, 0.8), (3.6, 1.0), (-4.1, 1.0), (zr, 0.9)]),
    )
    mb = MB()
    build_car_body(mb, P, m="paint_cream")
    arch_liners(mb, P, 1.12)
    # livery bands on sides and ends: teal skirt + teal stripe via side panels slightly offset
    def band(y0, y1, m, z0, z1, off=0.008):
        for sx in (-1, 1):
            zs = stations(z0, z1, 0.25)
            for a, b in zip(zs, zs[1:]):
                xa = sx * (P["hw"](a) + off); xb = sx * (P["hw"](b) + off)
                mb.panel([(xa, y0, a), (xb, y0, b), (xb, y1, b), (xa, y1, a)], m)
    band(0.40, 1.02, "paint_accent", zr + 0.25, zf - 0.25)
    band(1.02, 1.12, "paint_accent", zr + 0.25, zf - 0.25, off=0.010)
    band(1.98, 2.08, "paint_accent", zr + 0.3, 2.9, off=0.010)
    # windshield (two panes) - front face is rounded; place on sloped front
    windshield(mb, P, 4.40, 4.02, 1.36, 2.62, inset=0.06)
    # destination sign above windshield
    z_s = 4.20; y_s0, y_s1 = 2.66, 2.98
    dz = 4.02 - 4.40; dy = 2.62 - 1.36
    slope = dz / dy
    def front_z(y):
        return 4.40 + slope * (y - 1.36) + 0.24   # proud of the rounded nose
    w = 1.70
    zA = front_z(y_s0); zB = front_z(y_s1)
    mb.panel([(-w / 2, y_s0, zA), (w / 2, y_s0, zA), (w / 2, y_s1, zB), (-w / 2, y_s1, zB)], "dest_sign", [(0, 0), (1, 0), (1, 1), (0, 1)])
    mb.box((0, (y_s0 + y_s1) / 2, (zA + zB) / 2 - 0.08), (w + 0.12, y_s1 - y_s0 + 0.08, 0.14), "trim")
    # side destination sign near front on curb side
    # side windows
    wz = [(3.05, 1.75), (1.65, 0.35), (0.25, -1.05), (-1.15, -2.45), (-2.55, -3.95)]
    for sx in (-1, 1):
        for (a, b) in wz:
            side_windows(mb, sx, [(a, b, 1.25, 2.42, 2.42)], lambda z, y: side_x(P, z, y), None)
        # driver window + front door glass on right side; rear side window
        side_windows(mb, sx, [(4.05, 3.15, 1.25, 2.40, 2.42)], lambda z, y: side_x(P, z, y), None)
    # doors on curb side: right side when facing +Z is -X
    sx = -1
    for (a, b) in [(3.95, 3.25)]:
        pass
    # front door (double) on -X side near front, rear door mid
    for (a, b) in [(3.12, 2.05), (-0.95, -1.95)]:
        x = sx * (P["hw"]((a + b) / 2) + 0.012)
        mb.panel([(x, 0.42, a), (x, 0.42, b), (x, 2.45, b), (x, 2.45, a)], "trim")
        for (za, zb) in [(a - 0.04, (a + b) / 2 + 0.01), ((a + b) / 2 - 0.01, b + 0.04)]:
            mb.panel([(x + sx * 0.006, 1.05, za), (x + sx * 0.006, 1.05, zb), (x + sx * 0.006, 2.36, zb), (x + sx * 0.006, 2.36, za)], "glass_side")
        mb.box((x + sx * 0.008, 1.45, (a + b) / 2), (0.01, 2.0, 0.03), "trim_grey")
    # side logo both sides
    for s2 in (-1, 1):
        z0, z1 = -0.6, 1.5
        y0, y1 = 1.20 - 0.02, 1.20 + 0.50
        x = s2 * (P["hw"](0) + 0.014)
        pts = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
        if s2 > 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        else:
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        mb.panel(pts, "side_logo", uvs)
    # rear window
    mb.panel([(-0.85, 1.72, zr - 0.19), (0.85, 1.72, zr - 0.19), (0.85, 2.52, zr - 0.10), (-0.85, 2.52, zr - 0.10)], "glass")
    # headlights / tail
    for s2 in (-1, 1):
        mb.rbox((s2 * 0.86, 0.86, zf + 0.035), (0.36, 0.24, 0.06), 0.06, "headlight", axis="z")
        mb.rbox((s2 * 1.08, 0.86, zf + 0.0), (0.10, 0.20, 0.06), 0.03, "indicator", axis="z")
        mb.rbox((s2 * 0.98, 1.05, zr - 0.03), (0.18, 0.50, 0.05), 0.04, "taillight", axis="z")
        mb.box((s2 * 0.98, 0.86, zr - 0.058), (0.13, 0.10, 0.006), "reverse")
    # front grille / bumper
    mb.rbox((0, 0.84, zf + 0.03), (1.0, 0.30, 0.05), 0.04, "trim", axis="z")
    for i in range(3):
        mb.box((0, 0.76 + i * 0.08, zf + 0.058), (0.92, 0.02, 0.006), "trim_grey")
    mb.rbox((0, 0.50, zf + 0.05), (2.40, 0.26, 0.18), 0.08, "trim", axis="y", n=4)
    mb.rbox((0, 0.52, zr - 0.05), (2.40, 0.26, 0.18), 0.08, "trim", axis="y", n=4)
    plate(mb, zf + 0.15, 0.50, True, m="plate_bus")
    plate(mb, zr - 0.15, 0.80, False, m="plate_bus")
    # mirrors: big transit mirrors on arms
    for s2 in (-1, 1):
        x = s2 * 1.27
        mb.tube([(s2 * 1.15, 2.55, 4.25), (s2 * 1.50, 2.50, 4.35), (s2 * 1.52, 2.05, 4.35)], 0.022, "trim", seg=6)
        mb.rbox((s2 * 1.52, 1.95, 4.35), (0.16, 0.46, 0.08), 0.05, "trim", axis="z")
        mb.panel([(s2 * 1.52 - 0.06, 1.75, 4.305), (s2 * 1.52 + 0.06, 1.75, 4.305), (s2 * 1.52 + 0.06, 2.15, 4.305), (s2 * 1.52 - 0.06, 2.15, 4.305)], "chrome")
    # roof AC unit
    mb.rbox((0, 3.27, -0.6), (1.70, 0.24, 2.6), 0.10, "paint_cream", axis="y", n=4)
    for i in range(6):
        mb.box((0, 3.395, -1.6 + i * 0.38), (1.3, 0.012, 0.06), "trim_grey")
    mb.rbox((0, 3.22, 2.2), (1.2, 0.12, 0.9), 0.05, "trim_grey", axis="y")  # roof hatch
    # wipers
    for s2 in (-0.45, 0.45):
        pass
    body = mb.finish("Body")
    wheels = wheel_set("bus", 0.47, 0.30, P["axles"], 1.08, "bus")
    # rotate meshes so the bus faces +X (placeholder bus node faces +X). Game (x,y,z) -> (z, y, -x)
    # == Blender rotation of +90 deg about Z. Wheel origins stay at the wheel centres so they can spin.
    Rb = Matrix.Rotation(math.radians(90), 4, "Z")
    for ob in [body] + wheels:
        ob.data.transform(Rb)
        ob.location = Rb @ ob.location
    bpy.context.view_layer.update()
    return body, wheels, P, dict(length=L + 0.12, width=2.56 + 0.5, height=3.40)

BUILDERS = {
    "bus_harbor_loop": bus,
    "car_pnw_wagon": wagon,
    "car_compact_sedan": sedan,
    "car_harbor_pickup": pickup,
    "car_trade_van": van,
}

def tri_count(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    return n

def export(name, body, wheels):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    body.parent = root
    for w in wheels:
        w.parent = root
    bpy.ops.object.select_all(action="DESELECT")
    for ob in [root, body] + wheels:
        ob.select_set(True)
    path = os.path.join(GLB, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_image_format="AUTO")
    return path

def main():
    stats = {}
    for name, fn in BUILDERS.items():
        reset_scene()
        body, wheels, P, dims = fn()
        bpy.context.view_layer.update()
        tris = tri_count(body) + sum(tri_count(w) for w in wheels)
        path = export(name, body, wheels)
        # bounds in game frame
        pts = []
        for ob in [body] + wheels:
            for c in ob.bound_box:
                w = ob.matrix_world @ Vector(c)
                pts.append((w.x, w.z, -w.y))
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
        stats[name] = dict(tris_total=tris, tris_body=tri_count(body), tris_per_wheel=tri_count(wheels[0]),
                           wheel_nodes=[w.name for w in wheels],
                           bounds_game=dict(x=[round(min(xs), 3), round(max(xs), 3)], y=[round(min(ys), 3), round(max(ys), 3)], z=[round(min(zs), 3), round(max(zs), 3)]),
                           wheel_positions_blender={w.name: [round(v, 3) for v in w.location] for w in wheels},
                           bytes=os.path.getsize(path), surfaces=[m.name for m in body.data.materials])
        print("BUILT", name, json.dumps(stats[name]))
    with open(os.path.join(HERE, "build_stats.json"), "w") as f:
        json.dump(stats, f, indent=1)

main()
