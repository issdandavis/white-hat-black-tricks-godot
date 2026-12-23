#!/usr/bin/env python3
"""
Curved PNW cedar/fir log skate structures for Harbor End (Blender 5.3 -> GLB).

curved_log_ramp : side-by-side curved logs forming a rideable transition whose vertical
                  bend is a clothoid (curvature grows linearly), eased into the flat entry
                  and flattened at the upper lip by angled counter-push struts behind it.
curved_log_wall : stacked horizontal curved logs forming a banked berm whose plan curvature
                  is a clothoid (tight bank -> tapered runout), braced on the outside by
                  angled counter-push buttress logs.

Blender frame: ramp travel = +Y, wall length = +Y.  glTF export Y-up: Blender (x,y,z) -> Godot (x, z, -y).
Layout (centrelines, frames, curvature) exported to assets/curved_log_layout.json in GODOT coords.
"""
import bpy, bmesh, math, json, os
import numpy as np
from mathutils import Vector

ROOT = "/workspace/ml-locomotion-skate"
TEX = os.path.join(ROOT, "assets/textures")
OUT = os.path.join(ROOT, "assets")
rng = np.random.default_rng(11)

# ---------------- shared curve math ----------------
def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)

# RAMP params
RAMP_L = 6.4
RAMP_KMAX = 0.34          # rad/m  (radius ~2.9 m) at the lip end of the clothoid
RAMP_ENTRY_EASE = 1.1
RAMP_LIP_EASE_START = 4.2
RAMP_HALF_W = 1.9

def ramp_profile(n=321):
    s = np.linspace(0, RAMP_L, n)
    k = RAMP_KMAX * (s / RAMP_L)
    # counter-push taper: struts at entry push the bend flat, lip struts flatten the top
    taper = np.array([smoothstep(0.0, RAMP_ENTRY_EASE, x) for x in s])
    kt = k * taper
    # Counter-push at the lip: opposing struts behind the top force the bend to reverse so the
    # pitch tapers back down to ~0 (flat log deck) instead of ending steep.
    u = np.array([smoothstep(RAMP_LIP_EASE_START, RAMP_L, x) for x in s])
    theta_pre = np.concatenate([[0.0], np.cumsum(0.5 * (kt[1:] + kt[:-1]) * np.diff(s))])
    # blend pitch toward 0 over the lip zone: theta_new = theta_pre * (1-u) ; derive kt from it
    theta_new = theta_pre * (1.0 - u)
    kt = np.gradient(theta_new, s)
    th = np.concatenate([[0.0], np.cumsum(0.5 * (kt[1:] + kt[:-1]) * np.diff(s))])
    y = np.concatenate([[0.0], np.cumsum(0.5 * (np.cos(th[1:]) + np.cos(th[:-1])) * np.diff(s))])
    z = np.concatenate([[0.0], np.cumsum(0.5 * (np.sin(th[1:]) + np.sin(th[:-1])) * np.diff(s))])
    return s, y, z, th, k, kt

# WALL params
WALL_L = 12.0
WALL_KMAX = 0.26          # tight bank at s=0
WALL_FLAT = 2.2           # straight lead-in before the tight bank
WALL_RUNOUT = 2.4
WALL_COURSES = 6
LOG_D = 0.30

def wall_plan(n=481):
    s = np.linspace(0, WALL_L, n)
    k = np.array([WALL_KMAX * (1.0 - smoothstep(0.0, WALL_FLAT, x)) if x < WALL_FLAT else
                  WALL_KMAX * max(0.0, 1.0 - (x - WALL_FLAT) / (WALL_L - WALL_FLAT - WALL_RUNOUT)) ** 1.35 for x in s])
    # counter-push buttress taper: curvature eases out over the runout (no abrupt end)
    taper = np.array([1.0 - smoothstep(WALL_L - WALL_RUNOUT, WALL_L, x) for x in s])
    kt = k * taper
    psi = np.concatenate([[0.0], np.cumsum(0.5 * (kt[1:] + kt[:-1]) * np.diff(s))])
    x = np.concatenate([[0.0], np.cumsum(0.5 * (np.sin(psi[1:]) + np.sin(psi[:-1])) * np.diff(s))])
    y = np.concatenate([[0.0], np.cumsum(0.5 * (np.cos(psi[1:]) + np.cos(psi[:-1])) * np.diff(s))])
    # bank angle: steep at tight bank, tapering to a low runout
    bank = np.array([math.radians(50.0) * (1.0 - 0.72 * smoothstep(WALL_FLAT, WALL_L, xx)) for xx in s])
    return s, x, y, psi, k, kt, bank

# ---------------- blender helpers ----------------
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat_tex(name, alb, nrm=None, rough_tex=None, rough=0.8, metal=0.0, uv_scale=(1, 1)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(TEX, alb), check_existing=True)
    img.pack()
    t.image = img
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if nrm:
        tn = nt.nodes.new("ShaderNodeTexImage")
        imn = bpy.data.images.load(os.path.join(TEX, nrm), check_existing=True)
        imn.colorspace_settings.name = "Non-Color"
        imn.pack()
        tn.image = imn
        nmn = nt.nodes.new("ShaderNodeNormalMap")
        nmn.inputs["Strength"].default_value = 1.0
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nt.links.new(tn.outputs["Color"], nmn.inputs["Color"])
        nt.links.new(nmn.outputs["Normal"], b.inputs["Normal"])
    if rough_tex:
        tr = nt.nodes.new("ShaderNodeTexImage")
        imr = bpy.data.images.load(os.path.join(TEX, rough_tex), check_existing=True)
        imr.colorspace_settings.name = "Non-Color"
        imr.pack()
        tr.image = imr
        nt.links.new(mp.outputs["Vector"], tr.inputs["Vector"])
        nt.links.new(tr.outputs["Color"], b.inputs["Roughness"])
    return m

def mat_flat(name, col, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def tube(self, centers, frames, radii, nseg=14, mat=0, cap_mat=1, caps=True, u_len=1.6, v_circ=0.9, phase=0.0):
        """centers: list Vector; frames: list (N1, N2) unit normals; radii: list (r1, r2) or float."""
        rings = []
        dist = [0.0]
        for i in range(1, len(centers)):
            dist.append(dist[-1] + (centers[i] - centers[i-1]).length)
        for i, c in enumerate(centers):
            n1, n2 = frames[i]
            r = radii[i]
            r1, r2 = (r, r) if isinstance(r, float) else r
            ring = []
            for j in range(nseg):
                a = 2 * math.pi * j / nseg + phase
                # organic diameter variation
                wob = 1.0 + 0.035 * math.sin(3 * a + i * 0.37 + phase * 5) + 0.02 * math.sin(7 * a - i * 0.21)
                ring.append(self.bm.verts.new(c + n1 * (math.cos(a) * r1 * wob) + n2 * (math.sin(a) * r2 * wob)))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for j in range(nseg):
                jn = (j + 1) % nseg
                f = self.bm.faces.new((rings[i][j], rings[i][jn], rings[i+1][jn], rings[i+1][j]))
                f.material_index = mat
                f.smooth = True
                u0, u1 = j / nseg * (2 * math.pi * 0.15 / v_circ) * 6, (j + 1) / nseg * (2 * math.pi * 0.15 / v_circ) * 6
                v0, v1 = dist[i] / u_len, dist[i+1] / u_len
                for loop, uvv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                    loop[self.uv].uv = uvv
        if caps:
            for idx, ring in ((0, rings[0]), (-1, rings[-1])):
                c = centers[idx]
                n1, n2 = frames[idx]
                fc = self.bm.faces.new(ring if idx == -1 else list(reversed(ring)))
                fc.material_index = cap_mat
                for loop in fc.loops:
                    d = loop.vert.co - c
                    loop[self.uv].uv = (0.5 + 0.47 * d.dot(n1) / 0.17, 0.5 + 0.47 * d.dot(n2) / 0.17)

    def box_between(self, a, b, w, h, mat=2):
        d = (b - a)
        L = d.length
        dn = d.normalized()
        up = Vector((0, 0, 1))
        if abs(dn.dot(up)) > 0.95:
            up = Vector((1, 0, 0))
        s1 = dn.cross(up).normalized()
        s2 = dn.cross(s1).normalized()
        vs = []
        for p in (a, b):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                vs.append(self.bm.verts.new(p + s1 * sx * w * 0.5 + s2 * sy * h * 0.5))
        idx = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        for f_i in idx:
            f = self.bm.faces.new([vs[k] for k in f_i])
            f.material_index = mat

    def finish(self, name, mats):
        me = bpy.data.meshes.new(name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        for m in mats:
            ob.data.materials.append(m)
        return ob

def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True,
                              export_materials="EXPORT", export_image_format="AUTO")
    print("Exported", path)

def g(v):
    """Blender -> Godot coords"""
    return [round(float(v[0]), 5), round(float(v[2]), 5), round(float(-v[1]), 5)]

layout = {"note": "Godot coordinates; generated by blender/build_curved_logs.py"}

# =====================================================================
# RAMP
# =====================================================================
def build_ramp():
    clear()
    bark = mat_tex("LogBark", "log_bark_albedo.png", "log_bark_normal.png", "log_bark_roughness.png")
    endg = mat_tex("LogEndgrain", "log_endgrain_albedo.png", rough=0.62)
    iron = mat_flat("DarkIron", (0.07, 0.07, 0.075), rough=0.48, metal=0.85)
    b = Builder()
    s, y, z, th, k, kt = ramp_profile()
    n = len(s)
    # deck logs: side-by-side along X, each following the profile. radius top sits on profile + r
    nlogs = 14
    r_deck = 0.145
    xs = np.linspace(-RAMP_HALF_W + r_deck, RAMP_HALF_W - r_deck, nlogs)
    for li, x in enumerate(xs):
        rvar = r_deck * (1.0 + 0.07 * math.sin(li * 2.3))
        centers, frames, radii = [], [], []
        for i in range(n):
            nrm = Vector((0.0, -math.sin(th[i]), math.cos(th[i])))
            c = Vector((x + 0.01 * math.sin(s[i] * 1.7 + li), y[i], z[i])) - nrm * rvar
            # slight sag between supports for organic look
            centers.append(c)
            frames.append((Vector((1, 0, 0)), nrm))
            radii.append(rvar)
        # shorten alternate logs? keep full length, ends cut
        b.tube(centers, frames, radii, nseg=14, phase=li * 0.7)
    # side rails: larger curved logs on both sides, sitting higher
    for sx in (-1, 1):
        centers, frames, radii = [], [], []
        for i in range(n):
            nrm = Vector((0.0, -math.sin(th[i]), math.cos(th[i])))
            c = Vector((sx * (RAMP_HALF_W + 0.17), y[i], z[i])) + nrm * 0.10
            centers.append(c)
            frames.append((Vector((1, 0, 0)), nrm))
            radii.append(0.19)
        b.tube(centers, frames, radii, nseg=16, phase=sx)

    # iron strap bands across the deck at intervals + bolts
    for ss in (0.9, 2.6, 4.3, 5.9):
        i = int(np.argmin(np.abs(s - ss)))
        nrm = Vector((0.0, -math.sin(th[i]), math.cos(th[i])))
        tan = Vector((0.0, math.cos(th[i]), math.sin(th[i])))
        for sx in (-1.2, 0.0, 1.2):
            c = Vector((sx, y[i], z[i])) + nrm * 0.004
            b.box_between(c - tan * 0.045, c + tan * 0.045, 1.1, 0.012, mat=2)
        for sx in (-RAMP_HALF_W + 0.15, RAMP_HALF_W - 0.15):
            c = Vector((sx, y[i], z[i])) + nrm * 0.012
            b.tube([c, c + nrm * 0.03], [(Vector((1, 0, 0)), tan)] * 2, [0.028, 0.024], nseg=8, mat=2, cap_mat=2)

    # substructure: longitudinal bearer logs under the deck + cross sleepers
    for sx in (-1.35, 0.0, 1.35):
        centers, frames = [], []
        step = 4
        for i in range(0, n, step):
            nrm = Vector((0.0, -math.sin(th[i]), math.cos(th[i])))
            c = Vector((sx, y[i], z[i])) - nrm * (2 * r_deck + 0.13)
            if c.z < 0.13:
                c.z = 0.13
            centers.append(c)
            frames.append((Vector((1, 0, 0)), nrm))
        b.tube(centers, frames, [0.13] * len(centers), nseg=12)

    # COUNTER-PUSH STRUTS (angled compression logs behind/under the ramp)
    # entry group: push forward-up against the start of the bend -> keeps entry tangent to flat
    # lip group: push back-down against the top of the bend -> flattens the lip into a deck
    struts = []
    def strut(base, top, r=0.105):
        d = top - base
        dn = d.normalized()
        up = Vector((1, 0, 0))
        s1 = dn.cross(up).normalized()
        s2 = dn.cross(s1).normalized()
        b.tube([base, top], [(s1, s2)] * 2, [r * 1.08, r * 0.95], nseg=12)
        struts.append((g(base), g(top)))
    for sx in (-1.35, 1.35):
        for (s_top, back) in ((1.35, -1.25), (2.35, -1.35)):
            i = int(np.argmin(np.abs(s - s_top)))
            top = Vector((sx, y[i], max(0.12, z[i] - 0.30)))
            base = Vector((sx, y[i] + back, 0.0))
            strut(base, top)
        for (s_top, fwd) in ((5.25, 1.35), (6.05, 1.15)):
            i = int(np.argmin(np.abs(s - s_top)))
            top = Vector((sx, y[i], z[i] - 0.32))
            base = Vector((sx, y[i] + fwd, 0.0))
            strut(base, top, r=0.115)
    # rear support posts at the lip
    il = n - 1
    for sx in (-1.35, 0.0, 1.35):
        top = Vector((sx, y[il] + 0.05, z[il] - 0.30))
        b.tube([Vector((sx, y[il] + 0.05, 0.0)), top], [(Vector((1, 0, 0)), Vector((0, 1, 0)))] * 2, [0.14, 0.13], nseg=12)
    # cross tie logs at the feet of strut groups
    for yy in (y[int(np.argmin(np.abs(s - 1.35)))] - 1.25, y[il] + 1.2):
        b.tube([Vector((-1.7, yy, 0.11)), Vector((1.7, yy, 0.11))], [(Vector((0, 0, 1)), Vector((0, 1, 0)))] * 2, [0.11, 0.11], nseg=10)

    # flat log deck continuing past the flattened lip (joins the mirrored descent ramp)
    DECK_LEN = 1.3
    lip_y, lip_z = float(y[-1]), float(z[-1])
    for li, x in enumerate(xs):
        rvar = r_deck * (1.0 + 0.07 * math.sin(li * 2.3))
        cs = [Vector((x, lip_y, lip_z - rvar)), Vector((x, lip_y + DECK_LEN, lip_z - rvar))]
        b.tube(cs, [(Vector((1, 0, 0)), Vector((0, 0, 1)))] * 2, [rvar, rvar], nseg=14, phase=li * 0.7)
    for sx in (-1, 1):
        cs = [Vector((sx * (RAMP_HALF_W + 0.17), lip_y, lip_z + 0.10)), Vector((sx * (RAMP_HALF_W + 0.17), lip_y + DECK_LEN, lip_z + 0.10))]
        b.tube(cs, [(Vector((1, 0, 0)), Vector((0, 0, 1)))] * 2, [0.19, 0.19], nseg=16)
    for sx in (-1.35, 0.0, 1.35):
        cs = [Vector((sx, lip_y, 0.0)), Vector((sx, lip_y, lip_z - 0.30))]
        b.tube(cs, [(Vector((1, 0, 0)), Vector((0, 1, 0)))] * 2, [0.13, 0.13], nseg=10)
    ob = b.finish("curved_log_ramp", [bark, endg, iron])
    export(os.path.join(OUT, "curved_log_ramp.glb"))
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print("RAMP tris", tris)

    # centreline samples (top riding surface) in blender coords -> godot
    cl = []
    for i in range(0, n, 4):
        cl.append({"s": round(float(s[i]), 4), "p": g((0.0, y[i], z[i])),
                   "pitch_deg": round(math.degrees(th[i]), 3),
                   "k_raw": round(float(k[i]), 5), "k_tapered": round(float(kt[i]), 5)})
    layout["ramp"] = {
        "length": RAMP_L, "half_width": RAMP_HALF_W, "k_max": RAMP_KMAX,
        "lip_height": round(float(z[-1]), 4), "lip_y_blender": round(float(y[-1]), 4),
        "lip_pitch_deg": round(math.degrees(th[-1]), 3),
        "profile": cl, "counter_push_struts": struts, "tris": tris,
        "deck_top_offset": 0.0, "deck_len": DECK_LEN,
    }

# =====================================================================
# WALL
# =====================================================================
def build_wall():
    clear()
    bark = mat_tex("LogBark", "log_bark_albedo.png", "log_bark_normal.png", "log_bark_roughness.png")
    endg = mat_tex("LogEndgrain", "log_endgrain_albedo.png", rough=0.62)
    iron = mat_flat("DarkIron", (0.07, 0.07, 0.075), rough=0.48, metal=0.85)
    b = Builder()
    s, X, Y, psi, k, kt, bank = wall_plan()
    n = len(s)
    r = LOG_D * 0.5
    spacing = LOG_D * 0.93

    def frame_at(i):
        T = Vector((math.sin(psi[i]), math.cos(psi[i]), 0.0))
        Nl = Vector((-math.cos(psi[i]), math.sin(psi[i]), 0.0))  # left normal (inside of left turn)
        return T, Nl

    # stacked logs: course 0 rests on ground at the foot; each higher course steps OUTWARD (right, -Nl)
    # and UP along the bank angle.
    for c in range(WALL_COURSES):
        centers, frames, radii = [], [], []
        rc = r * (1.0 + 0.05 * math.sin(c * 1.9))
        for i in range(n):
            T, Nl = frame_at(i)
            out = -Nl
            d = c * spacing
            p = Vector((X[i], Y[i], 0.0)) + out * (d * math.cos(bank[i])) + Vector((0, 0, r + d * math.sin(bank[i])))
            centers.append(p)
            frames.append((Nl, Vector((0, 0, 1))))
            radii.append(rc)
        b.tube(centers, frames, radii, nseg=12, phase=c * 0.9)
    # top cap log slightly larger (coping log)
    centers, frames = [], []
    c = WALL_COURSES
    for i in range(n):
        T, Nl = frame_at(i)
        out = -Nl
        d = c * spacing
        p = Vector((X[i], Y[i], 0.0)) + out * (d * math.cos(bank[i])) + Vector((0, 0, r + d * math.sin(bank[i])))
        centers.append(p)
        frames.append((Nl, Vector((0, 0, 1))))
    b.tube(centers, frames, [r * 1.12] * n, nseg=14)

    # iron straps binding the stack at intervals + bolts
    for ss in np.linspace(0.8, WALL_L - 0.8, 7):
        i = int(np.argmin(np.abs(s - ss)))
        T, Nl = frame_at(i)
        out = -Nl
        foot = Vector((X[i], Y[i], 0.0)) - Nl * (r * 1.02)
        dtop = WALL_COURSES * spacing
        top = Vector((X[i], Y[i], 0.0)) + out * (dtop * math.cos(bank[i])) + Vector((0, 0, r + dtop * math.sin(bank[i]))) + (-out) * 0 + Vector((0, 0, r * 1.15))
        # strap follows the bank slope on the riding face, slightly offset inward
        a = foot + Vector((0, 0, r * 0.2))
        bdir = (top - a).normalized()
        b.box_between(a - Nl * 0.0, top - Nl * 0.0, 0.07, 0.018, mat=2)
        for q in (a.lerp(top, 0.15), a.lerp(top, 0.85)):
            b.tube([q - Nl * 0.0, q - Nl * 0.035], [(T, Vector((0, 0, 1)))] * 2, [0.03, 0.026], nseg=8, mat=2, cap_mat=2)

    # COUNTER-PUSH BUTTRESS LOGS on the outside of the bend, angled to oppose the lateral
    # thrust of the curve; denser & steeper at the tight bank, shorter toward the runout.
    butts = []
    anchors = []
    for ss in np.arange(0.6, WALL_L - 1.2, 1.35):
        i = int(np.argmin(np.abs(s - ss)))
        T, Nl = frame_at(i)
        out = -Nl
        tight = float(kt[i] / WALL_KMAX)
        ctop = WALL_COURSES - 1
        d = ctop * spacing
        top = Vector((X[i], Y[i], 0.0)) + out * (d * math.cos(bank[i]) + r * 0.9) + Vector((0, 0, r + d * math.sin(bank[i])))
        reach = 1.05 + 0.75 * tight
        # angled along the wall direction (opposing the bend) as well as outward
        base = Vector((X[i], Y[i], 0.0)) + out * (d * math.cos(bank[i]) + reach) - T * (0.55 + 0.45 * tight)
        base.z = 0.0
        dn = (top - base).normalized()
        s1 = dn.cross(Vector((0, 0, 1))).normalized() if abs(dn.z) < 0.95 else Vector((1, 0, 0))
        s2 = dn.cross(s1).normalized()
        b.tube([base, top], [(s1, s2)] * 2, [0.135, 0.12], nseg=12)
        # stone/timber foot pad
        b.tube([base - Vector((0, 0, 0.0)), base + Vector((0, 0, 0.16))], [(Vector((1, 0, 0)), Vector((0, 1, 0)))] * 2, [0.24, 0.22], nseg=10, mat=0, cap_mat=1)
        butts.append({"top": g(top), "base": g(base), "tightness": round(tight, 4)})
        # short secondary kicker strut near tight bank
        if tight > 0.55:
            top2 = Vector((X[i], Y[i], 0.0)) + out * (1.5 * spacing * math.cos(bank[i]) + r * 0.9) + Vector((0, 0, r + 1.5 * spacing * math.sin(bank[i])))
            base2 = base + T * 0.9 + out * 0.1
            dn2 = (top2 - base2).normalized()
            q1 = dn2.cross(Vector((0, 0, 1))).normalized()
            q2 = dn2.cross(q1).normalized()
            b.tube([base2, top2], [(q1, q2)] * 2, [0.105, 0.095], nseg=10)
            butts.append({"top": g(top2), "base": g(base2), "tightness": round(tight, 4)})

    ob = b.finish("curved_log_wall", [bark, endg, iron])
    export(os.path.join(OUT, "curved_log_wall.glb"))
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print("WALL tris", tris)

    plan = []
    for i in range(0, n, 6):
        T, Nl = frame_at(i)
        plan.append({"s": round(float(s[i]), 4), "foot": g((X[i], Y[i], 0.0)),
                     "tangent": g(T), "inward": g(Nl),
                     "k_raw": round(float(k[i]), 5), "k_tapered": round(float(kt[i]), 5),
                     "bank_deg": round(math.degrees(bank[i]), 3)})
    layout["wall"] = {"length": WALL_L, "k_max": WALL_KMAX, "courses": WALL_COURSES, "log_d": LOG_D,
                      "spacing": spacing, "plan": plan, "buttresses": butts, "tris": tris}

build_ramp()
build_wall()
with open(os.path.join(OUT, "curved_log_layout.json"), "w") as f:
    json.dump(layout, f, indent=1)
print("layout written")
print("ramp lip h", layout["ramp"]["lip_height"], "lip pitch", layout["ramp"]["lip_pitch_deg"])
