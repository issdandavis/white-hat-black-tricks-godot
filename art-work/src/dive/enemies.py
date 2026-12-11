"""Aethermoor floor-1 enemies (Graphy 2, ours, PG): Wickrunner, Plinth Guard, Banner Kite, Lampwell Seneschal.
blender -b --python enemies.py [-- wickrunner plinth_guard banner_kite seneschal]
-> art-work/dive/enemies/<name>.glb, source/<name>.blend, enemy_stats.json
Rigs: every bone points +Z (roll 0), so pose values are bone-local: loc (x=side(+left), y=up, z=forward), rot X+ = pitch forward,
rot Y = yaw (twist about vertical), rot Z = roll. Front = -Y in Blender = +Z in Godot. Parts are rigid-skinned (one bone each),
ribbons and tails blend along their chains. Tell markers (flame, ring, ribbon, arcs) are built tiny and scaled up by their bone,
so the rest/bind pose shows no marker. Clips at 30 fps, named <enemy>_<clip>."""
import bpy, bmesh, math, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, dive_lib as L; importlib.reload(L)
from mathutils import Vector, Euler, Matrix
OUT = L.ART + "/dive/enemies"; os.makedirs(OUT + "/source", exist_ok=True)
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STATS = {}
def mats():
    T = L.EN_TEX
    return dict(
        bronze=L.mat_pbr("EN_Bronze", "bronze", folder=T, rough=0.35, metal=1.0),
        dark_bronze=L.mat_pbr("EN_BronzeDark", "bronze", folder=T, rough=0.45, metal=1.0, tint="#8A5A32"),
        electrum=L.mat_pbr("EN_Electrum", "electrum", folder=T, rough=0.22, metal=1.0, emit="#E8D6A0", emit_strength=0.2),
        tell_gold=L.mat_pbr("EN_TellGold", color="#E8D6A0", rough=0.3, emit="#FFD878", emit_strength=6.0),
        tell_celadon=L.mat_pbr("EN_TellCeladon", color="#3EE0C4", rough=0.3, emit="#3EE0C4", emit_strength=5.0),
        glass=L.mat_pbr("EN_FrostedGlass", color="#E8F0E6", rough=0.45, emit="#E8D6A0", emit_strength=0.25),
        flame=L.mat_pbr("EN_WickFlame", color="#FFE9B0", rough=0.5, emit="#E8D6A0", emit_strength=8.0),
        stone=L.mat_pbr("EN_Ashlar", "block", folder=L.LW_TEX, rough=0.8),
        celadon=L.mat_pbr("EN_Celadon", color="#3EE0C4", rough=0.2, emit="#3EE0C4", emit_strength=0.8),
        linen_teal=L.mat_pbr("EN_LinenTeal", "linen_teal", folder=T, rough=0.8),
        linen_pale=L.mat_pbr("EN_LinenPale", "linen_pale", folder=T, rough=0.8),
        wood_spar=L.mat_pbr("EN_WoodSpar", "wood_spar", folder=T, rough=0.7),
        wood_staff=L.mat_pbr("EN_WoodStaff", "wood_staff", folder=T, rough=0.65),
        helm=L.mat_pbr("EN_Helm", "bronze", folder=T, rough=0.3, metal=1.0, tint="#E0C890"),
    )
for _n in ("EN_LinenTeal", "EN_LinenPale"): pass
class Build:
    def __init__(s, name):
        s.name = name; s.bm = bmesh.new(); s.vg = {}; s.mats = []; s.mi = {}
    def m(s, key, M):
        if key not in s.mi: s.mi[key] = len(s.mats); s.mats.append(M[key])
        return s.mi[key]
    def add(s, verts, bone, w=1.0):
        for v in verts: s.vg.setdefault(v, []).append((bone, w))
    def box(s, bone, c, sz, mat): s.add(L.box(s.bm, c, sz, mat), bone)
    def cyl(s, bone, c, r1, r2, h, seg, mat, axis=None, prof=None):
        vs = L.cyl(s.bm, (0, 0, 0), r1, r2, h, seg=seg, mat=mat, prof=prof)
        if axis is not None:
            R = Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized()).to_matrix()
            for v in vs: v.co = R @ v.co
        for v in vs: v.co += Vector(c)
        s.add(vs, bone); return vs
    def sphere(s, bone, c, r, mat, seg=24, rings=12, sc=(1, 1, 1)):
        res = bmesh.ops.create_uvsphere(s.bm, u_segments=seg, v_segments=rings, radius=r)
        vs = res["verts"]
        for v in vs: v.co = Vector((v.co.x * sc[0], v.co.y * sc[1], v.co.z * sc[2])) + Vector(c)
        for f in {f for v in vs for f in v.link_faces}: f.material_index = mat
        s.add(vs, bone); return vs
    def torus(s, bone, c, R, r, mat, seg=32, rseg=8, plane="XY"):
        vs = []; rings = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; ring = []
            for j in range(rseg):
                b = 2 * math.pi * j / rseg
                p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                if plane == "XZ": p = Vector((p.x, p.z, p.y))
                v = s.bm.verts.new(p + Vector(c)); ring.append(v); vs.append(v)
            rings.append(ring)
        for i in range(seg):
            for j in range(rseg):
                s.bm.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % rseg], rings[i][(j + 1) % rseg])).material_index = mat
        s.add(vs, bone); return vs
    def lathe(s, bone, prof, mat, seg=48, c=(0, 0, 0)):
        """prof: list of (r, z) bottom->top."""
        rings = []
        for r_, z in prof:
            rings.append([s.bm.verts.new((c[0] + r_ * math.cos(2 * math.pi * i / seg), c[1] + r_ * math.sin(2 * math.pi * i / seg), c[2] + z)) for i in range(seg)])
        for k in range(len(rings) - 1):
            for i in range(seg):
                j = (i + 1) % seg
                s.bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i])).material_index = mat
        vs = [v for r in rings for v in r]; s.add(vs, bone); return vs
    def poly(s, bone, pts, mat, weights=None):
        vs = [s.bm.verts.new(p) for p in pts]; f = s.bm.faces.new(vs); f.material_index = mat
        if weights: [s.vg.setdefault(v, []).extend(weights[i]) for i, v in enumerate(vs)]
        else: s.add(vs, bone)
        return vs
    def finish(s, rig, uv_tile=0.6):
        s.bm.verts.index_update(); idx = {v: v.index for v in s.vg}
        o = L.obj_from_bm(s.bm, s.name + "_Mesh", s.mats)
        L.uv_box(o, uv_tile, 3)
        groups = {}
        for v, lst in s.vg.items():
            tot = sum(w for _, w in lst)
            for b, w in lst:
                if b not in groups: groups[b] = o.vertex_groups.new(name=b)
                groups[b].add([idx[v]], w / tot, "REPLACE")
        o.parent = rig; mod = o.modifiers.new("Armature", "ARMATURE"); mod.object = rig
        return o
def make_rig(name, bones):
    arm = bpy.data.armatures.new(name + "_Armature"); rig = bpy.data.objects.new(name + "_Rig", arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for bn, head, parent, *rest in bones:
        e = arm.edit_bones.new(bn); e.head = Vector(head); e.tail = Vector(head) + Vector((0, 0, rest[0] if rest else 0.1)); e.roll = 0
        if parent: e.parent = arm.edit_bones[parent]
        e.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in rig.pose.bones: pb.rotation_mode = "XYZ"
    rig.animation_data_create(); return rig
def clip(rig, enemy, name, frames, keys, loop=True):
    """keys: list of (frame, {bone: {r:(x,y,z) deg, l:(x,y,z), s:float|tuple}}). Missing values carry forward."""
    act = bpy.data.actions.new(f"{enemy}_{name}"); act.use_fake_user = True
    rig.animation_data.action = act
    used = sorted({b for _, d in keys for b in d})
    if loop and keys[-1][0] != frames: keys = keys + [(frames, keys[0][1])]
    state = {b: {"r": (0, 0, 0), "l": (0, 0, 0), "s": (1, 1, 1)} for b in used}
    for f, d in keys:
        for b, v in d.items():
            for k in ("r", "l", "s"):
                if k in v:
                    val = v[k]; state[b][k] = (val, val, val) if (k == "s" and not isinstance(val, (tuple, list))) else tuple(val)
        for b in used:
            pb = rig.pose.bones[b]; st = state[b]
            pb.rotation_euler = [math.radians(a) for a in st["r"]]; pb.location = st["l"]; pb.scale = st["s"]
            pb.keyframe_insert("rotation_euler", frame=f + 1, group=b); pb.keyframe_insert("location", frame=f + 1, group=b)
            pb.keyframe_insert("scale", frame=f + 1, group=b)
    for pb in rig.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    tr = rig.animation_data.nla_tracks.new(); tr.name = act.name; tr.strips.new(act.name, 1, act); tr.mute = True
    rig.animation_data.action = None
    return (name, frames, round(frames / 30, 3), loop)
def ship(enemy, rig, meshes, clips, extra=None):
    root = rig
    tris = sum(L.tris(m) for m in meshes)
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/source/{enemy}.blend")
    L.export(root, f"{OUT}/{enemy}.glb")
    STATS[enemy] = {"tris": tris, "bones": len(rig.data.bones), "clips": [{"name": f"{enemy}_{c[0]}", "frames": c[1], "sec": c[2], "loop": c[3]} for c in clips]}
    if extra: STATS[enemy].update(extra)
    print("ENEMY", enemy, json.dumps(STATS[enemy]))
# ======================= WICKRUNNER (0.65 m) =======================
def wickrunner():
    L.reset(); M = mats(); E = "wickrunner"
    rig = make_rig(E, [("Root", (0, 0, 0), None), ("hips", (0, 0, 0.27), "Root"),
        ("thigh_l", (0.085, 0, 0.27), "hips"), ("shin_l", (0.1, 0, 0.14), "thigh_l"),
        ("thigh_r", (-0.085, 0, 0.27), "hips"), ("shin_r", (-0.1, 0, 0.14), "thigh_r"),
        ("body", (0, 0, 0.3), "hips"), ("wick", (0, -0.21, 0.5), "body", 0.03), ("flame", (0, -0.21, 0.52), "wick", 0.06)])
    b = Build(E); br, gl, fl, el, db = b.m("bronze", M), b.m("glass", M), b.m("flame", M), b.m("electrum", M), b.m("dark_bronze", M)
    for s_, sx in (("l", 1), ("r", -1)):
        b.cyl("thigh_" + s_, (sx * 0.085, 0, 0.14), 0.018, 0.02, 0.14, 8, br, axis=(sx * 0.1, 0, 1))
        b.cyl("shin_" + s_, (sx * 0.1, 0, 0.012), 0.014, 0.017, 0.13, 8, br)
        b.cyl("shin_" + s_, (sx * 0.1, -0.01, 0.0), 0.045, 0.04, 0.014, 12, db)        # foot pad
        b.sphere("thigh_" + s_, (sx * 0.085, 0, 0.27), 0.026, db, 10, 6)               # hip knuckle
        b.sphere("shin_" + s_, (sx * 0.1, 0, 0.14), 0.02, db, 10, 6)                    # knee
    b.cyl("hips", (0, 0, 0.25), 0.11, 0.1, 0.04, 24, db)                               # hip plate
    b.lathe("body", [(0.11, 0.28), (0.17, 0.33), (0.175, 0.36), (0.15, 0.385)], br, 32)  # bronze cup
    b.sphere("body", (0, 0, 0.46), 0.15, gl, 28, 14, (1, 1, 0.92))                     # frosted glass globe
    b.lathe("body", [(0.07, 0.585), (0.055, 0.61), (0.03, 0.63), (0.012, 0.65)], br, 20)  # top collar + finial (0.65 m)
    b.cyl("body", (0, -0.02, 0.43), 0.045, 0.03, 0.2, 16, br, axis=(0, -1, 0.35))      # spout toward the front
    b.cyl("wick", (0, -0.21, 0.49), 0.012, 0.01, 0.03, 8, db)
    # flame: teardrop; flame bone stretches it along the coming path in the tell
    b.lathe("flame", [(0.0, 0.515), (0.022, 0.53), (0.026, 0.55), (0.016, 0.585), (0.0, 0.62)], fl, 16, c=(0, -0.21, 0))
    me = b.finish(rig, 0.25)
    F = lambda v: v
    idle_k = [(0, {"hips": {"l": (0, 0, 0)}, "flame": {"s": 1.0}, "body": {"r": (0, 0, 0)}, "thigh_l": {"r": (0, 0, 0)}, "thigh_r": {"r": (0, 0, 0)}}),
              (15, {"hips": {"l": (0, -0.008, 0)}, "flame": {"s": (1.08, 0.9, 1.08)}, "body": {"r": (0, 0, 2)}}),
              (30, {"hips": {"l": (0, 0, 0)}, "flame": {"s": (0.94, 1.12, 0.94)}, "body": {"r": (0, 0, 0)}}),
              (45, {"hips": {"l": (0, -0.008, 0)}, "flame": {"s": (1.05, 0.95, 1.05)}, "body": {"r": (0, 0, -2)}})]
    cl = [clip(rig, E, "idle", 60, idle_k)]
    mv = []
    for k, f in enumerate((0, 4, 8, 12)):
        ph = [1, 0, -1, 0][k]
        mv.append((f, {"thigh_l": {"r": (35 * ph, 0, 0)}, "thigh_r": {"r": (-35 * ph, 0, 0)},
                       "shin_l": {"r": (-25 * max(0, -ph) if ph else -30, 0, 0)}, "shin_r": {"r": (-25 * max(0, ph) if ph else -30, 0, 0)},
                       "hips": {"l": (0, 0.025 * abs(ph) - 0.012, 0)}, "body": {"r": (8, 0, 4 * ph)}, "flame": {"r": (-20, 0, 0), "s": (0.9, 1.15, 0.9)}}))
    cl.append(clip(rig, E, "move", 16, mv))                      # scuttle, 0.53 s cycle (game speed ~2.4 m/s)
    cl.append(clip(rig, E, "tell", 14, [                          # 0.45 s: glass clears (game), wick leans, flame stretches ~12 cm on the path
        (0, {"hips": {"l": (0, 0, 0)}, "body": {"r": (0, 0, 0)}, "wick": {"r": (0, 0, 0)}, "flame": {"r": (0, 0, 0), "s": 1.0},
             "thigh_l": {"r": (0, 0, 0)}, "thigh_r": {"r": (0, 0, 0)}, "shin_l": {"r": (0, 0, 0)}, "shin_r": {"r": (0, 0, 0)}}),
        (5, {"hips": {"l": (0, -0.05, 0.02)}, "body": {"r": (-10, 0, 0)}, "thigh_l": {"r": (-25, 0, 0)}, "thigh_r": {"r": (-25, 0, 0)},
             "shin_l": {"r": (40, 0, 0)}, "shin_r": {"r": (40, 0, 0)}, "wick": {"r": (30, 0, 0)}, "flame": {"r": (40, 0, 0), "s": (0.8, 1.8, 0.8)}}),
        (14, {"hips": {"l": (0, -0.06, -0.02)}, "body": {"r": (12, 0, 0)}, "wick": {"r": (55, 0, 0)}, "flame": {"r": (25, 0, 0), "s": (0.7, 3.0, 0.7)}})], loop=False))
    cl.append(clip(rig, E, "attack", 15, [                        # 0.5 s dash-lunge; the game moves it 3 m in ~0.35 s
        (0, {"hips": {"l": (0, -0.06, -0.02)}, "body": {"r": (12, 0, 0)}, "wick": {"r": (55, 0, 0)}, "flame": {"r": (25, 0, 0), "s": (0.7, 3.0, 0.7)},
             "thigh_l": {"r": (-25, 0, 0)}, "thigh_r": {"r": (-25, 0, 0)}, "shin_l": {"r": (40, 0, 0)}, "shin_r": {"r": (40, 0, 0)}}),
        (3, {"hips": {"l": (0, 0.03, 0.08)}, "body": {"r": (28, 0, 0)}, "thigh_l": {"r": (-60, 0, 0)}, "thigh_r": {"r": (-55, 0, 0)},
             "shin_l": {"r": (-10, 0, 0)}, "shin_r": {"r": (-5, 0, 0)}, "flame": {"r": (-50, 0, 0), "s": (1.3, 1.6, 1.3)}}),
        (10, {"hips": {"l": (0, 0.0, 0.05)}, "body": {"r": (18, 0, 0)}, "thigh_l": {"r": (20, 0, 0)}, "thigh_r": {"r": (-20, 0, 0)}, "flame": {"r": (-30, 0, 0), "s": 1.2}}),
        (15, {"hips": {"l": (0, 0, 0)}, "body": {"r": (0, 0, 0)}, "wick": {"r": (0, 0, 0)}, "thigh_l": {"r": (0, 0, 0)}, "thigh_r": {"r": (0, 0, 0)},
              "shin_l": {"r": (0, 0, 0)}, "shin_r": {"r": (0, 0, 0)}, "flame": {"r": (0, 0, 0), "s": 1.0}})], loop=False))
    cl.append(clip(rig, E, "hit", 9, [
        (0, {"body": {"r": (0, 0, 0)}, "hips": {"l": (0, 0, 0)}, "flame": {"s": 1.0, "r": (0, 0, 0)}}),
        (2, {"body": {"r": (-22, 0, 6)}, "hips": {"l": (0, 0.02, -0.04)}, "flame": {"s": 0.5, "r": (-40, 0, 0)}}),
        (9, {"body": {"r": (0, 0, 0)}, "hips": {"l": (0, 0, 0)}, "flame": {"s": 1.0, "r": (0, 0, 0)}})], loop=False))
    cl.append(clip(rig, E, "stumble", 30, [                       # PG pratfall after a missed lunge: legs tangle, tips over, pops up
        (0, {"Root": {"r": (0, 0, 0), "l": (0, 0, 0)}, "thigh_l": {"r": (0, 0, 0)}, "thigh_r": {"r": (0, 0, 0)}, "body": {"r": (0, 0, 0)}}),
        (5, {"thigh_l": {"r": (20, 0, -25)}, "thigh_r": {"r": (-20, 0, 25)}, "Root": {"r": (0, 0, 15)}}),
        (11, {"Root": {"r": (0, 0, 80), "l": (0.1, 0.05, 0)}, "body": {"r": (0, 0, 10)}}),
        (20, {"Root": {"r": (0, 0, 80), "l": (0.1, 0.05, 0)}, "thigh_l": {"r": (40, 0, -10)}, "thigh_r": {"r": (-40, 0, 10)}}),
        (30, {"Root": {"r": (0, 0, 0), "l": (0, 0, 0)}, "thigh_l": {"r": (0, 0, 0)}, "thigh_r": {"r": (0, 0, 0)}, "body": {"r": (0, 0, 0)}})], loop=False))
    cl.append(clip(rig, E, "defeat", 36, [                        # de-res 1.2 s: freeze, flicker, legs then globe then flame wink out (spawn warm sparks)
        (0, {"body": {"s": 1.0, "r": (0, 0, 0)}, "thigh_l": {"s": 1.0}, "thigh_r": {"s": 1.0}, "flame": {"s": 1.0}, "hips": {"l": (0, 0, 0)}}),
        (6, {"body": {"s": 1.04, "r": (-8, 0, 3)}}), (9, {"body": {"s": 0.97}}),
        (12, {"thigh_l": {"s": 1.0}, "thigh_r": {"s": 1.0}}),
        (18, {"thigh_l": {"s": 0.001}, "thigh_r": {"s": 0.001}, "hips": {"l": (0, 0.06, 0)}, "body": {"s": 1.0}}),
        (26, {"body": {"s": 0.001}, "flame": {"s": 1.8}}),
        (32, {"flame": {"s": 2.2}}), (36, {"flame": {"s": 0.001}, "body": {"s": 0.001}})], loop=False))
    ship(E, rig, [me], cl, {"height_m": 0.65, "tell_sec": 0.45, "attack": "dash-lunge 3 m"})
# ======================= PLINTH GUARD (2.25 m) =======================
def plinth_guard():
    L.reset(); M = mats(); E = "plinth_guard"
    rig = make_rig(E, [("Root", (0, 0, 0), None), ("pelvis", (0, 0, 0.5), "Root"),
        ("thigh_l", (0.24, 0, 0.5), "pelvis"), ("foot_l", (0.26, 0, 0.12), "thigh_l"),
        ("thigh_r", (-0.24, 0, 0.5), "pelvis"), ("foot_r", (-0.26, 0, 0.12), "thigh_r"),
        ("body", (0, 0, 0.62), "pelvis"), ("head", (0, 0, 1.55), "body"),
        ("shoulder_l", (0.36, 0, 1.45), "body"), ("shield", (0.32, -0.36, 1.15), "shoulder_l"),
        ("tell_ring", (0.32, -0.41, 1.15), "shield"), ("arm_r", (-0.36, 0, 1.45), "body")])
    b = Build(E); st, br, db, el, ce, tg = b.m("stone", M), b.m("bronze", M), b.m("dark_bronze", M), b.m("electrum", M), b.m("celadon", M), b.m("tell_gold", M)
    for s_, sx in (("l", 1), ("r", -1)):
        b.box("foot_" + s_, (sx * 0.26, -0.05, 0.07), (0.32, 0.46, 0.14), db)
        b.box("foot_" + s_, (sx * 0.26, -0.27, 0.05), (0.3, 0.04, 0.08), el)            # electrum toe plate (stomp glows in game)
        b.cyl("thigh_" + s_, (sx * 0.25, 0, 0.13), 0.07, 0.08, 0.38, 12, br)               # piston leg
        b.cyl("foot_" + s_, (sx * 0.26, 0, 0.14), 0.1, 0.1, 0.06, 12, db)
    b.cyl("pelvis", (0, 0, 0.46), 0.44, 0.42, 0.14, 40, db)                                # base ring
    flute = lambda a: 1 - 0.03 * (0.5 + 0.5 * math.cos(16 * a))
    b.cyl("body", (0, 0, 0.6), 0.36, 0.35, 0.64, 64, st, prof=flute)                        # drum 1
    b.cyl("body", (0, 0, 1.24), 0.375, 0.375, 0.05, 48, br)                                 # bronze joint band
    b.cyl("head", (0, 0, 1.29), 0.35, 0.33, 0.56, 64, st, prof=flute)                       # drum 2
    b.torus("head", (0, -0.335, 1.6), 0.13, 0.022, ce, 24, 8, "XZ")                         # celadon wreath inlay (the face; stagger point)
    for k in range(10):                                                                       # wreath leaves (little bronze lozenges)
        a = 2 * math.pi * k / 10; b.sphere("head", (0.13 * math.cos(a), -0.345, 1.6 + 0.13 * math.sin(a)), 0.03, br, 8, 4, (1.0, 0.4, 0.55))
    b.cyl("head", (0, 0, 1.85), 0.34, 0.46, 0.14, 48, br)                                   # capital echinus (bronze)
    b.box("head", (0, 0, 2.07), (0.92, 0.7, 0.18), st)                                      # abacus to 2.16
    b.box("head", (0, 0, 2.205), (0.5, 0.4, 0.09), el)                                      # top cap to 2.25 m
    b.box("shoulder_l", (0.4, 0, 1.45), (0.16, 0.28, 0.24), db)                              # clamp
    b.box("shoulder_l", (0.36, -0.18, 1.3), (0.1, 0.36, 0.1), br)                            # clamp arm
    b.cyl("shield", (0.32, -0.34, 1.15), 0.4, 0.4, 0.07, 40, st, axis=(0, -1, 0))            # stone shield disc (width to 0.72 m on the left)
    b.torus("shield", (0.32, -0.41, 1.15), 0.4, 0.025, br, 40, 6, "XZ")                      # bronze rim
    b.cyl("shield", (0.32, -0.41, 1.15), 0.08, 0.06, 0.04, 20, br, axis=(0, -1, 0))          # boss
    # tell ring: built at 1/100 size around the rim; the tell scales tell_ring 0.01 -> 1 (bone rest scale 1 = tiny)
    b.torus("tell_ring", (0.32, -0.41, 1.15), 0.0043, 0.0003, tg, 40, 6, "XZ")   # centred ON the bone head (scale pivot)
    b.box("arm_r", (-0.42, -0.08, 1.38), (0.12, 0.3, 0.12), db)                              # right clamp stub (x to -0.48)
    me = b.finish(rig, 0.6)
    # tell_ring vertices sit 1/100 scale around their own centre; move the bone head to the ring centre so scaling grows in place
    cl = []
    rest = {"pelvis": {"l": (0, 0, 0), "r": (0, 0, 0)}, "body": {"r": (0, 0, 0)}, "head": {"r": (0, 0, 0)}, "shoulder_l": {"r": (0, 0, 0)},
            "shield": {"l": (0, 0, 0), "r": (0, 0, 0)}, "tell_ring": {"s": 1.0}, "thigh_l": {"r": (0, 0, 0), "l": (0, 0, 0)}, "thigh_r": {"r": (0, 0, 0), "l": (0, 0, 0)},
            "foot_l": {"r": (0, 0, 0)}, "foot_r": {"r": (0, 0, 0)}, "arm_r": {"r": (0, 0, 0)}}
    cl.append(clip(rig, E, "idle", 72, [(0, rest), (36, {"body": {"r": (1.5, 2, 0)}, "head": {"r": (0, -3, 0)}, "shield": {"l": (0, -0.01, 0.01)}, "pelvis": {"l": (0, -0.01, 0)}})]))
    W = []
    for k, f in enumerate((0, 9, 18, 27)):
        ph = [1, 0, -1, 0][k]
        W.append((f, {"thigh_l": {"l": (0, 0.08 * max(0, ph), 0.12 * ph), "r": (0, 0, 0)}, "thigh_r": {"l": (0, 0.08 * max(0, -ph), -0.12 * ph), "r": (0, 0, 0)},
                      "foot_l": {"r": (-8 * ph, 0, 0)}, "foot_r": {"r": (8 * ph, 0, 0)},
                      "pelvis": {"l": (0, -0.02 * (1 - abs(ph)), 0), "r": (0, 0, 4 * ph)}, "body": {"r": (2, 6 * ph, 0)}, "head": {"r": (0, -4 * ph, 0)}}))
    cl.append(clip(rig, E, "move", 36, W))                         # stompy 1.2 s cycle (game speed ~0.9 m/s; turn slowly, ~60 deg/s)
    cl.append(clip(rig, E, "tell", 18, [                           # 0.60 s: joints lock, gold ring lights on the rim, 0.2 m forward lean
        (0, rest), (4, {"tell_ring": {"s": 30.0}, "pelvis": {"l": (0, -0.03, 0)}}),
        (10, {"tell_ring": {"s": 100.0}, "shield": {"l": (0, 0, -0.06)}, "body": {"r": (-3, 0, 0)}}),
        (18, {"tell_ring": {"s": 108.0}, "body": {"r": (7, 0, 0)}, "pelvis": {"l": (0, -0.05, 0.05)}, "shield": {"l": (0, 0, 0.02)}})], loop=False))
    cl.append(clip(rig, E, "attack", 18, [                         # 0.6 s shove (game moves it 2.5 m forward over frames 2-10)
        (0, {"tell_ring": {"s": 108.0}, "body": {"r": (7, 0, 0)}, "pelvis": {"l": (0, -0.05, 0.05), "r": (0, 0, 0)}, "shield": {"l": (0, 0, 0.02), "r": (0, 0, 0)},
             "thigh_l": {"l": (0, 0, 0)}, "thigh_r": {"l": (0, 0, 0)}, "shoulder_l": {"r": (0, 0, 0)}}),
        (4, {"shield": {"l": (0, 0.0, 0.45), "r": (-6, 0, 0)}, "body": {"r": (16, 0, 0)}, "thigh_l": {"l": (0, 0.05, 0.25)}, "thigh_r": {"l": (0, 0, -0.18)}, "tell_ring": {"s": 60.0}}),
        (10, {"shield": {"l": (0, 0, 0.35)}, "body": {"r": (12, 0, 0)}, "tell_ring": {"s": 1.0}}),
        (18, rest)], loop=False))
    cl.append(clip(rig, E, "hit", 11, [(0, rest), (3, {"body": {"r": (-9, 0, -4)}, "head": {"r": (-6, 8, 0)}, "pelvis": {"l": (0, 0, -0.06)}}), (11, rest)], loop=False))
    cl.append(clip(rig, E, "stagger", 45, [(0, rest), (4, {"head": {"r": (-14, 0, 9)}, "body": {"r": (-6, 0, -5)}}),   # wreath struck: wobble, easy hit window 1.5 s
        (15, {"head": {"r": (8, 0, -7)}, "body": {"r": (4, 0, 6)}}), (27, {"head": {"r": (-4, 0, 4)}, "body": {"r": (-2, 0, -3)}}), (45, rest)], loop=False))
    cl.append(clip(rig, E, "defeat", 42, [                         # 1.4 s de-res: capital, shield, drums wink out; plinth stub (pelvis + feet) remains
        (0, rest), (5, {"body": {"r": (-6, 0, 3)}, "head": {"r": (0, 15, 0)}}), (8, {"head": {"s": 1.0}, "shield": {"s": 1.0}, "body": {"s": 1.0}}),
        (18, {"head": {"s": 0.001}}), (26, {"shield": {"s": 0.001}, "shoulder_l": {"r": (0, 0, 0)}}), (36, {"body": {"s": 0.001}, "arm_r": {"r": (0, 0, 0)}}),
        (42, {"body": {"s": 0.001}})], loop=False))
    ship(E, rig, [me], cl, {"height_m": 2.25, "width_at_shield_m": 1.1, "tell_sec": 0.6, "attack": "shove 2.5 m"})
# ======================= BANNER KITE (1.5 m span) =======================
def banner_kite():
    L.reset(); M = mats(); E = "banner_kite"
    tail = [("tail_01", (0, 0.22, 0)), ("tail_02", (0, 0.77, 0)), ("tail_03", (0, 1.32, 0)), ("tail_04", (0, 1.87, 0))]
    bones = [("Root", (0, 0, 0), None), ("body", (0, 0, 0), "Root"), ("beak", (0, -0.28, 0), "body"),
             ("wing_l", (0.04, 0, 0), "body"), ("wing_r", (-0.04, 0, 0), "body"), ("ribbon_tell", (0, -0.42, 0), "Root")]
    prev = "body"
    for n, h in tail: bones.append((n, h, prev)); prev = n
    rig = make_rig(E, bones)
    for m_ in ("EN_LinenTeal", "EN_LinenPale"): pass
    b = Build(E); lt, lp, ws, br, tc = b.m("linen_teal", M), b.m("linen_pale", M), b.m("wood_spar", M), b.m("bronze", M), b.m("tell_celadon", M)
    for key in ("linen_teal", "linen_pale", "tell_celadon"): M[key].use_backface_culling = False
    # spars (tilted 8 deg dihedral)
    b.cyl("body", (0, -0.3, 0), 0.014, 0.012, 0.55, 8, ws, axis=(0, 1, 0))
    for s_, sx in (("l", 1), ("r", -1)):
        b.cyl("wing_" + s_, (0, 0.02, 0), 0.012, 0.009, 0.75, 8, ws, axis=(sx, 0.18, math.tan(math.radians(8))))
        # linen delta half (double-sided): nose -> tip -> trailing root, 3x4 subdiv so it can billow
        nose, tip, tr = Vector((0, -0.3, 0.005)), Vector((sx * 0.75, 0.15, 0.105)), Vector((0, 0.22, 0.005))
        grid = []
        for i in range(5):
            row = []
            for j in range(4):
                u, v = i / 4, j / 3
                p = nose.lerp(tip, u).lerp(tr.lerp(tip, u), v); p.z += 0.03 * math.sin(math.pi * u) * math.sin(math.pi * v)
                row.append(b.bm.verts.new(p))
            grid.append(row)
        for i in range(4):
            for j in range(3):
                q = (grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]) if sx > 0 else (grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])
                b.bm.faces.new(q).material_index = lt
        for i in range(5):
            for j in range(4):
                v = grid[i][j]; w = i / 4
                b.vg.setdefault(v, []).extend([("wing_" + s_, 0.15 + 0.85 * w), ("body", 1.0 - 0.85 * w)])
    # keel pouch (pale linen, 0.35 m body) + bronze spear-beak
    b.sphere("body", (0, -0.02, -0.03), 0.07, lp, 16, 8, (0.8, 2.5, 0.9))
    b.cyl("beak", (0, -0.25, -0.005), 0.035, 0.0, 0.16, 16, br, axis=(0, -1, 0))
    b.cyl("beak", (0, -0.25, -0.005), 0.04, 0.04, 0.02, 16, br, axis=(0, 1, 0))
    # tail: two ribbons, 2.2 m, blended along the tail chain
    chain_y = [0.22, 0.77, 1.32, 1.87, 2.42]
    for sx, mat in ((0.05, lt), (-0.05, lp)):
        N = 22; prevv = None
        for k in range(N + 1):
            y = 0.2 + 2.2 * k / N; w = 0.05 * (1 - 0.6 * k / N)
            a = b.bm.verts.new((sx - w / 2 + 0.03 * math.sin(k * 0.6) * (1 if sx > 0 else -1), y, -0.005)); c = b.bm.verts.new((sx + w / 2 + 0.03 * math.sin(k * 0.6) * (1 if sx > 0 else -1), y, -0.005))
            # weights to the two nearest tail bones
            seg = max(0, min(3, int((y - 0.22) / 0.55))); t = max(0, min(1, (y - chain_y[seg]) / 0.55))
            wts = [(tail[seg][0], 1 - t)] + ([(tail[seg + 1][0], t)] if seg < 3 else [])
            if y < 0.22: wts = [("body", 1.0)]
            for v in (a, c): b.vg.setdefault(v, []).extend(wts)
            if prevv: b.bm.faces.new((prevv[0], prevv[1], c, a)).material_index = mat
            prevv = (a, c)
    # ribbon tell: a straight celadon strip along local -Y (forward), built 1/100 long (4 m at scale 100)
    rv = [b.bm.verts.new(p) for p in ((-0.0004, -0.42, 0), (0.0004, -0.42, 0), (0.0004, -0.46, 0), (-0.0004, -0.46, 0))]
    b.bm.faces.new(rv).material_index = tc; b.add(rv, "ribbon_tell")
    me = b.finish(rig, 0.4)
    rest = {"Root": {"l": (0, 0, 0), "r": (0, 0, 0)}, "body": {"r": (0, 0, 0), "l": (0, 0, 0)}, "wing_l": {"r": (0, 0, 0)}, "wing_r": {"r": (0, 0, 0)},
            "beak": {"r": (0, 0, 0)}, "ribbon_tell": {"s": 1.0, "r": (0, 0, 0)}, "tail_01": {"r": (0, 0, 0)}, "tail_02": {"r": (0, 0, 0)}, "tail_03": {"r": (0, 0, 0)}, "tail_04": {"r": (0, 0, 0)}}
    def wave(ph, amp=12, lift=0):
        return {f"tail_0{i+1}": {"r": (lift + amp * math.sin(ph + i * 1.1) * 0.5, amp * math.sin(ph + i * 1.1 + 0.6), 0)} for i in range(4)}
    hov = []
    for k in range(5):
        ph = 2 * math.pi * k / 4; d = {"body": {"l": (0, 0.06 * math.sin(ph), 0), "r": (2 * math.sin(ph), 0, 3 * math.sin(ph + 1))},
              "wing_l": {"r": (0, 0, 7 * math.sin(ph))}, "wing_r": {"r": (0, 0, -7 * math.sin(ph))}}; d.update(wave(ph)); hov.append((12 * k, d))
    cl = [clip(rig, E, "idle", 48, hov[:-1] + [(48, hov[0][1])])]   # hover 1.6 s
    gl = []
    for k in range(5):
        ph = 2 * math.pi * k / 4; d = {"body": {"r": (6, 4 * math.sin(ph), 14 * math.sin(ph)), "l": (0, 0.03 * math.sin(2 * ph), 0)},
              "wing_l": {"r": (0, 0, 4 * math.sin(ph))}, "wing_r": {"r": (0, 0, -4 * math.sin(ph))}}; d.update(wave(ph * 1.5, 18)); gl.append((8 * k, d))
    cl.append(clip(rig, E, "move", 32, gl[:-1] + [(32, gl[0][1])]))   # glide/bank 1.07 s (game speed ~4 m/s)
    taut = {"wing_l": {"r": (0, 0, -6)}, "wing_r": {"r": (0, 0, 6)}}
    t1 = dict(rest); t2 = {"body": {"r": (-8, 0, 0)}, "ribbon_tell": {"s": (1, 40, 1), "r": (35, 0, 0)}}; t2.update(taut); t2.update(wave(0.5, 4, 10))
    t3 = {"body": {"r": (18, 0, 0), "l": (0, 0.08, 0)}, "ribbon_tell": {"s": (1.2, 100, 1.2), "r": (35, 0, 0)}}; t3.update(wave(1.0, 3, 15))
    cl.append(clip(rig, E, "tell", 15, [(0, t1), (6, t2), (15, t3)], loop=False))   # 0.50 s: cloth taut, celadon ribbon draws the stoop path (35 deg down, 4 m)
    a0 = dict(t3); a1 = {"body": {"r": (40, 0, 0), "l": (0, -0.1, -0.1)}, "wing_l": {"r": (0, -25, -10)}, "wing_r": {"r": (0, 25, 10)}, "ribbon_tell": {"s": (0.6, 60, 0.6)}}; a1.update(wave(2.0, 6, 25))
    a2 = {"body": {"r": (20, 0, 0), "l": (0, 0, 0)}, "wing_l": {"r": (0, 0, 0)}, "wing_r": {"r": (0, 0, 0)}, "ribbon_tell": {"s": 1.0, "r": (0, 0, 0)}}; a2.update(wave(3, 12))
    cl.append(clip(rig, E, "attack", 18, [(0, a0), (6, a1), (18, a2)], loop=False))  # 0.6 s stoop/dive along the ribbon path (game moves it)
    h1 = {"body": {"r": (-25, 10, 30)}, "wing_l": {"r": (0, 0, 25)}, "wing_r": {"r": (0, 0, -10)}}; h1.update(wave(1, 30))
    cl.append(clip(rig, E, "hit", 10, [(0, rest), (3, h1), (10, rest)], loop=False))
    fall = []
    for k in range(8):
        ph = k * 0.9; d = {"Root": {"l": (0.1 * math.sin(ph), -2.5 * (k / 7) ** 1.4, 0.1 * math.cos(ph)), "r": (25 * math.sin(ph), 45 * k, 35 * math.cos(ph))},
              "wing_l": {"r": (0, 0, 20 * math.sin(ph * 2))}, "wing_r": {"r": (0, 0, -20 * math.sin(ph * 2))}}
        d.update(wave(ph * 2, 30)); fall.append((5 * k, d))
    fall.append((40, {"body": {"s": 1.0}, "tail_01": {"s": 1.0}}))
    fall.append((48, {"body": {"s": 0.001}, "tail_01": {"s": 0.001}, "Root": {"l": (0.1, -2.5, 0)}}))
    cl.append(clip(rig, E, "defeat", 48, fall, loop=False))       # tail cut / tagged: flutters down 2.5 m in a spiral, then de-res (1.6 s)
    ship(E, rig, [me], cl, {"wingspan_m": 1.5, "body_m": 0.35, "tail_m": 2.2, "hover_agl_m": "2.5-3.5", "tell_sec": 0.5, "attack": "stoop along ribbon"})
# ======================= LAMPWELL SENESCHAL (3.2 m, mini-boss) =======================
def seneschal():
    L.reset(); M = mats(); E = "seneschal"
    rig = make_rig(E, [("Root", (0, 0, 0), None), ("pelvis", (0, 0, 1.05), "Root"),
        ("thigh_l", (0.32, 0, 1.05), "pelvis"), ("shin_l", (0.36, 0, 0.55), "thigh_l"),
        ("thigh_r", (-0.32, 0, 1.05), "pelvis"), ("shin_r", (-0.36, 0, 0.55), "thigh_r"),
        ("bell", (0, 0, 1.1), "pelvis"), ("helm", (0, 0, 2.78), "bell"),
        ("arm_r", (-0.62, 0, 2.45), "bell"), ("hand_r", (-0.95, -0.3, 1.75), "arm_r"), ("staff", (-0.95, -0.3, 1.75), "hand_r"),
        ("arm_l", (0.62, 0, 2.45), "bell"), ("hand_l", (0.9, -0.2, 1.75), "arm_l"),
        ("ring_tell", (0, 0, 0.03), "Root"), ("arc_tell", (0, 0, 0.04), "Root")])
    b = Build(E); br, el, hm, ws, ce, tg, db, lp = (b.m(k, M) for k in ("bronze", "electrum", "helm", "wood_staff", "celadon", "tell_gold", "dark_bronze", "linen_pale"))
    for s_, sx in (("l", 1), ("r", -1)):
        b.cyl("thigh_" + s_, (sx * 0.34, 0, 0.55), 0.08, 0.1, 0.5, 14, db)                    # skinny armored legs
        b.sphere("thigh_" + s_, (sx * 0.34, 0, 0.56), 0.11, br, 14, 8)                          # knee cop
        b.cyl("shin_" + s_, (sx * 0.36, 0, 0.1), 0.1, 0.075, 0.45, 14, br)                      # greave
        b.box("shin_" + s_, (sx * 0.36, -0.08, 0.06), (0.2, 0.38, 0.12), db)                    # sabaton
    # bell body: mouth r 0.9 at 1.0 m -> crown r 0.42 at 2.7 m (1.8 m wide)
    b.lathe("bell", [(0.86, 0.98), (0.9, 1.02), (0.88, 1.12), (0.74, 1.35), (0.6, 1.7), (0.52, 2.1), (0.46, 2.45), (0.42, 2.62), (0.3, 2.7), (0.0, 2.72)], br, 64)
    b.lathe("bell", [(0.905, 0.99), (0.93, 1.02), (0.905, 1.06)], el, 64)                       # electrum lip
    b.lathe("bell", [(0.0, 0.99), (0.85, 0.99)], db, 32)                                       # mouth underside
    b.torus("bell", (0, 0, 1.55), 0.66, 0.025, el, 64, 6)                                      # sound bow band
    b.cyl("bell", (0, 0, 2.62), 0.2, 0.18, 0.14, 24, db)                                       # neck
    # too-small ceremonial helm (+ plume), 3.2 m to the crest
    b.lathe("helm", [(0.17, 2.74), (0.19, 2.8), (0.19, 2.9), (0.16, 2.98), (0.08, 3.03), (0.0, 3.04)], hm, 32)
    b.box("helm", (0, -0.18, 2.86), (0.2, 0.03, 0.03), db)                                      # eye slit bar
    b.sphere("helm", (0, 0.02, 3.12), 0.06, lp, 12, 8, (0.6, 2.2, 1.4))                          # plume to ~3.2 m
    for s_, sx in (("l", 1), ("r", -1)):
        b.sphere("arm_" + s_, (sx * 0.62, 0, 2.45), 0.1, db, 14, 8)                              # pauldron knuckle
        hand = Vector((sx * (0.95 if sx < 0 else 0.9), -0.3 if sx < 0 else -0.2, 1.75)); sh = Vector((sx * 0.62, 0, 2.45))
        d = hand - sh; b.cyl("arm_" + s_, tuple(sh), 0.04, 0.035, d.length, 10, br, axis=tuple(d))
        b.sphere("hand_" + s_, tuple(hand), 0.07, db, 12, 8)
    # herald staff (3.4 m reach from the hand: 2.8 m shaft + crystal); held upright in the right hand
    b.cyl("staff", (-0.95, -0.3, 0.05), 0.03, 0.03, 2.75, 10, ws)
    b.lathe("staff", [(0.0, 2.8), (0.07, 2.9), (0.05, 3.05), (0.0, 3.15)], ce, 12, c=(-0.95, -0.3, 0))
    b.torus("staff", (-0.95, -0.3, 2.78), 0.045, 0.012, el, 16, 6)
    # tell markers (1/100 size): ring_tell = concentric floor ring (r 3.0 at x100), arc_tell = 180 deg gold floor arc in front (r 3.3)
    b.torus("ring_tell", (0, 0, 0.03), 0.03, 0.0005, tg, 64, 4)
    arc = []
    for i in range(33):
        a = math.pi * i / 32; ca, sa = math.cos(a), -math.sin(a)
        arc.append((b.bm.verts.new((0.031 * ca, 0.031 * sa, 0.04)), b.bm.verts.new((0.035 * ca, 0.035 * sa, 0.04))))
    for i in range(32): b.bm.faces.new((arc[i][0], arc[i + 1][0], arc[i + 1][1], arc[i][1])).material_index = tg
    b.add([v for p in arc for v in p], "arc_tell")
    me = b.finish(rig, 0.8)
    rest = {k: {"r": (0, 0, 0), "l": (0, 0, 0)} for k in ("pelvis", "bell", "helm", "arm_r", "hand_r", "arm_l", "thigh_l", "thigh_r", "shin_l", "shin_r")}
    rest.update({"ring_tell": {"s": 1.0}, "arc_tell": {"s": 1.0, "r": (0, 0, 0)}, "staff": {"r": (0, 0, 0)}})
    cl = [clip(rig, E, "idle", 72, [(0, rest), (36, {"bell": {"r": (0, 0, 2.5)}, "helm": {"r": (0, 0, -6), "l": (0.01, 0, 0)}, "pelvis": {"l": (0, -0.02, 0)}, "arm_l": {"r": (0, 0, 3)}})])]
    W = []
    for k, f in enumerate((0, 11, 22, 33)):
        ph = [1, 0, -1, 0][k]
        W.append((f, {"thigh_l": {"r": (-25 * ph, 0, 0)}, "thigh_r": {"r": (25 * ph, 0, 0)}, "shin_l": {"r": (20 * max(0, ph), 0, 0)}, "shin_r": {"r": (20 * max(0, -ph), 0, 0)},
                      "pelvis": {"l": (0, -0.04 * (1 - abs(ph)), 0), "r": (0, 0, 5 * ph)}, "bell": {"r": (3, 4 * ph, -4 * ph)}, "helm": {"r": (0, 0, 8 * ph)}}))
    cl.append(clip(rig, E, "move", 44, W))                         # waddle 1.47 s cycle (game ~1.2 m/s)
    cl.append(clip(rig, E, "tell_sweep", 15, [                     # 0.50 s: bell rings once (ring_tell expands), staff tip draws the gold arc on the floor
        (0, rest), (3, {"ring_tell": {"s": 30.0}, "bell": {"r": (0, 0, -3)}}),
        (8, {"ring_tell": {"s": 100.0}, "arc_tell": {"s": 60.0}, "arm_r": {"r": (-20, 30, 0)}, "bell": {"r": (0, 25, 0)}}),
        (15, {"ring_tell": {"s": 115.0}, "arc_tell": {"s": 100.0}, "arm_r": {"r": (-35, 55, 0)}, "bell": {"r": (-4, 40, 0)}})], loop=False))
    cl.append(clip(rig, E, "attack_sweep", 24, [                   # 0.8 s 180 deg staff sweep (safe: tight to the bell, or inside the pool's inner lip)
        (0, {"ring_tell": {"s": 115.0}, "arc_tell": {"s": 100.0}, "arm_r": {"r": (-35, 55, 0)}, "bell": {"r": (-4, 40, 0)}, "staff": {"r": (0, 0, 0)}}),
        (5, {"arm_r": {"r": (-80, 0, 0)}, "bell": {"r": (6, -30, 0)}, "staff": {"r": (-30, 0, 0)}, "ring_tell": {"s": 0.001}}),
        (10, {"arm_r": {"r": (-80, -80, 0)}, "bell": {"r": (6, -110, 0)}, "arc_tell": {"s": 100.0}}),
        (16, {"arm_r": {"r": (-50, -60, 0)}, "bell": {"r": (3, -140, 0)}, "arc_tell": {"s": 0.001}, "staff": {"r": (-10, 0, 0)}}),
        (24, rest)], loop=False))
    cl.append(clip(rig, E, "tell_call", 18, [                      # 0.60 s: second ring + staff raised; the helm slips a little (the joke)
        (0, rest), (6, {"ring_tell": {"s": 70.0}, "arm_r": {"r": (-30, 0, -20)}, "helm": {"r": (8, 0, 6)}}),
        (18, {"ring_tell": {"s": 120.0}, "arm_r": {"r": (-95, 0, -30)}, "helm": {"r": (14, 0, 10), "l": (0.02, -0.03, 0.02)}})], loop=False))
    cl.append(clip(rig, E, "call", 30, [                           # 1.0 s lamp-call: staff knocks twice (spawn 3 Wickrunners from the colonnade)
        (0, {"ring_tell": {"s": 120.0}, "arm_r": {"r": (-95, 0, -30)}, "helm": {"r": (14, 0, 10), "l": (0.02, -0.03, 0.02)}, "bell": {"r": (0, 0, 0)}}),
        (6, {"arm_r": {"r": (-60, 0, -10)}, "ring_tell": {"s": 0.001}, "bell": {"r": (-6, 0, 0)}}), (12, {"arm_r": {"r": (-95, 0, -30)}}),
        (18, {"arm_r": {"r": (-60, 0, -10)}, "bell": {"r": (-6, 0, 0)}}), (30, rest)], loop=False))
    cl.append(clip(rig, E, "hit", 11, [(0, rest), (3, {"bell": {"r": (-8, 0, 6)}, "helm": {"r": (-10, 0, -8)}, "pelvis": {"l": (0, 0, -0.08)}}), (11, rest)], loop=False))
    cl.append(clip(rig, E, "stagger", 60, [                        # 2.0 s: helm slides over its eyes, wanders blind (the opening)
        (0, rest), (6, {"helm": {"r": (35, 0, 0), "l": (0, -0.12, 0.05)}, "bell": {"r": (-6, 0, 5)}}),
        (20, {"bell": {"r": (4, 15, -6)}, "arm_l": {"r": (-40, 0, 20)}, "thigh_l": {"r": (-15, 0, 0)}}),
        (36, {"bell": {"r": (-3, -15, 6)}, "arm_l": {"r": (-20, 0, 35)}, "thigh_r": {"r": (-15, 0, 0)}, "thigh_l": {"r": (0, 0, 0)}}),
        (50, {"helm": {"r": (35, 0, 0), "l": (0, -0.12, 0.05)}, "arm_l": {"r": (-110, 0, 10)}, "thigh_r": {"r": (0, 0, 0)}}),   # pushes the helm back up
        (60, rest)], loop=False))
    cl.append(clip(rig, E, "defeat", 48, [                         # 1.6 s de-res into gold motes that refill the lamp-well
        (0, rest), (6, {"bell": {"r": (-5, 0, 4)}, "helm": {"r": (20, 0, 10)}}), (10, {"helm": {"s": 1.0}, "staff": {"s": 1.0}, "bell": {"s": 1.0}, "arm_l": {"s": 1.0}, "arm_r": {"s": 1.0}}),
        (18, {"helm": {"s": 0.001}, "helm": {"s": 0.001, "l": (0, 0.3, 0)}}), (24, {"staff": {"s": 0.001}}), (30, {"arm_l": {"s": 0.001}, "arm_r": {"s": 0.001}}),
        (40, {"bell": {"s": 0.001}, "pelvis": {"l": (0, 0.15, 0)}}), (44, {"thigh_l": {"s": 1.0}}), (48, {"thigh_l": {"s": 0.001}, "thigh_r": {"s": 0.001}})], loop=False))
    ship(E, rig, [me], cl, {"height_m": 3.2, "bell_width_m": 1.8, "staff_reach_m": 3.4, "fight_ring_m": 22, "tell_sec": {"sweep": 0.5, "call": 0.6}})
for n, f in (("wickrunner", wickrunner), ("plinth_guard", plinth_guard), ("banner_kite", banner_kite), ("seneschal", seneschal)):
    if ONLY and n not in ONLY: continue
    f()
    old = json.load(open(f"{OUT}/enemy_stats.json")) if os.path.exists(f"{OUT}/enemy_stats.json") else {}
    old.update(STATS); json.dump(old, open(f"{OUT}/enemy_stats.json", "w"), indent=1)
print("ENEMIES DONE")
