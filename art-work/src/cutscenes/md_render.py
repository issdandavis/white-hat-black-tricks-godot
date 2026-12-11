"""Moving-day test: render shots. usage: blender -b --python md_render.py -- <shot> [width] [samples]
shots: bg (empty Cafe Row set, golden hour) | p1 (wide arrival) | p6 (couch jam) | p6face (big-expression insert) | p8 (landing hold, indoor evening) | bgnight (the bg shot at last-bus night)
Writes float passes to /workspace/cs_moving_day_work/passes/<shot>_*.npy ; md_paint.py turns them into the painted panels.
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix, Euler
from md_common import *
from md_set import build_set, M, couch, bus, mats
import md_chars as ch

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SHOT = argv[0]; WIDTH = int(argv[1]) if len(argv) > 1 else 1104; SAMPLES = int(argv[2]) if len(argv) > 2 else 24
HEIGHT = int(round(WIDTH / float(os.environ.get('ASPECT', 16 / 9))))
TAG = os.environ.get('TAG', SHOT)
for _n in ("Cube", "Light", "Camera"):                 # Blender's default startup objects (the cube sat at the origin, hidden in the laundromat until p2)
    if _n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[_n], do_unlink=True)

# ---------------------------------------------------------------- light moods (swap = one function call, same set)
def light_golden():
    clear_lights(); world_sky(14, 150, 0.22)
    add_sun("Sun", 15, 150, 8.0, C("#FFB070"), 2.0)

def light_evening():
    """indoor evening on the landing: sun gone, sky violet-blue, warm practical lights (door, lantern) + pink/cyan neon bounce from the street"""
    clear_lights(); world_sky(-3.5, 150, 0.35, tint=(1.0, 0.82, 1.0))
    add_sun("AfterGlow", 1.0, 150, 0.9, C("#FF9A7A"), 6.0)                            # last orange on the horizon
    add_area("DoorSpill", (7.2, 5.0, -14.6), (7.2, 3.7, -11.0), 520, 2.4, C("#FFA45A"), "RECTANGLE")   # warm light from the open 3A door
    add_point("Lantern", (6.45, 5.5, -10.9), 140, C("#FFB46A"), 0.12)
    add_area("CafeNeon", (9.5, 3.0, -2.0), (7.2, 4.2, -11), 220, 3.0, C("#FF5AA6"))
    add_area("LaundryNeon", (3.5, 2.6, -2.0), (7.2, 4.2, -11), 120, 3.0, C("#5AF0FF"))
    add_area("FaceFill", (10.0, 6.0, -6.0), (7.2, 4.4, -11.5), 160, 4.0, C("#C8D0FF"))      # soft cool fill so faces read

def light_late_golden():
    clear_lights(); world_sky(10, 128, 0.2, tint=(1.0, 0.9, 0.9))
    add_sun("Sun", 10, 128, 8.5, C("#FF9E5A"), 2.0)
    add_area("SkyFill", (14, 6, 8), (7.2, 3.6, -9), 90, 6.0, C("#9FB4FF"))        # cool fill from the open sky so shadows go blue-violet, not black

def light_night():
    """last-bus night: same set and camera as the golden-hour still. Only light + emission change."""
    clear_lights(); world_sky(-9, 150, 0.07, tint=(0.75, 0.82, 1.25))
    add_sun("Moon", 30, 205, 0.35, C("#9FB4FF"), 3.0)
    for x in (-36, -22, -6, 9, 22, 38, 52, 66):
        add_point(f"lampL{x}", (x, 4.3, 0.2), 900, C("#FFB46A"), 0.14)
    for x in (-22, 22, 46):
        add_point(f"lampS{x}", (x, 4.3, 12.2), 700, C("#FFB46A"), 0.14)
    add_area("CafeNeonSpill", (15, 3.5, 0.5), (15, 0.5, 3), 260, 6.0, C("#FF7AB8"))
    add_area("LaundryNeonSpill", (0, 3.0, 0.5), (0, 0.5, 3), 180, 6.0, C("#7AF0FF"))
    for k, m in M.items():                                     # windows, signs, interior cards glow harder at night
        if not m.node_tree: continue
        f = 3.0 if k.startswith(("i_", "glass_warm")) else (2.2 if k.startswith("s_") else (1.8 if k in ("pink", "gold", "coral", "door_gold") else 1.0))
        if f == 1.0: continue
        for n in m.node_tree.nodes:
            if n.type == "EMISSION": n.inputs[1].default_value *= f
            if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value > 0: n.inputs["Emission Strength"].default_value *= f

# ---------------------------------------------------------------- shots
def shot_bg(with_people=False):
    build_set(with_bus=with_people, with_street_couch=with_people)
    light_golden()
    camera((31, 3.7, 10.6), (-5, 4.3, -3), lens=30)

def shot_bgnight():
    build_set(with_bus=False, with_street_couch=False)
    light_night()
    camera((31, 3.7, 10.6), (-5, 4.3, -3), lens=30)

def shot_p1():
    build_set(with_bus=True, with_street_couch=True)
    light_golden()
    camera((31, 3.7, 10.6), (-5, 4.3, -3), lens=30)
    # Jules stepping off the bus at the stop, bag in hand (tiny at this distance: it is the scale cue)
    j = ch.load_char("jules"); ch.set_action(j, "jules_walk", 14); ch.freeze(j); ch.place(j, (-8.0, 0.1, -0.3), 160)

def build_landing_couch(loc, rot):
    c = couch("couch_landing", loc, rot)
    return c

def cw(par, x, y, z):
    """world position of a point given in a couch's local GAME frame (x right, y up, z toward front)"""
    return par.matrix_world @ Vector((x, -z, y))

def cheek_look(rig, yaw_deg, pitch_deg):
    ch.rot_bone(rig, "head", "z", yaw_deg); ch.rot_bone(rig, "head", "x", pitch_deg)

def shot_p8():
    build_set(with_bus=False, with_street_couch=False)
    light_evening()
    cp = couch("couch_landing", (7.2, 3.62, -11.2), (4, 4, 13))
    bpy.context.view_layer.update()
    # --- Mara: has claimed the left end. Hands on hips, weight on one leg, smug. Stands at the couch's left arm on the stair side.
    mara = ch.load_char("mara"); ch.set_action(mara, "mara_idle_relaxed", 40); ch.freeze(mara)
    ch.place(mara, (6.72, 3.5, -10.5), -14)
    ch.rot_bone(mara, "spine_02", "z", -6); cheek_look(mara, 8, -2)
    ch.apply_finger_pose(mara, "mara_grip_l", "l"); ch.apply_finger_pose(mara, "mara_grip_r", "r")
    pel = mara.matrix_world @ mara.pose.bones["pelvis"].head
    for side, sx in (("l", 1), ("r", -1)):
        ch.ik(mara, "lowerarm_" + side, pel + mara.matrix_world.to_3x3() @ Vector((0.22 * sx, 0.0, 0.14)), pel + mara.matrix_world.to_3x3() @ Vector((0.75 * sx, 0.35, 0.3)), name="mh_" + side)
    ch.face(mara, {"exp_smirk": 0.85, "fx_brow_up_L": 0.5, "fx_squint_R": 0.25})
    # --- Theo: in the doorway, holding out the soda (second can up in his other hand)
    theo = ch.load_char("theo"); ch.set_action(theo, "theo_idle_relaxed", 40); ch.freeze(theo)
    ch.place(theo, (7.55, 3.5, -12.75), -4)
    ch.apply_finger_pose(theo, "theo_grip_l", "l"); ch.apply_finger_pose(theo, "theo_grip_r", "r")
    ch.rot_bone(theo, "spine_03", "x", 5)
    tp = theo.matrix_world
    _, hand_l = ch.reach(theo, "l", g(0.0, -0.1, 1.0) - g(0, 0, 0) + Vector((0.12, 0, 0)), 0.97)       # left arm: straight out toward Jules
    _, hand_r = ch.reach(theo, "r", Vector((-0.25, 0.1, 1.0)), 0.8, 0.3)                                   # right arm: second can up like a trophy
    can_m = mat("can_cream", C("#F2E2B2"), 0.35, metal=0.2); can_b = mat("can_band", C("#FFCC40"), 0.35, emit=C("#FFCC40"), emit_strength=0.15)
    for nm, hb in (("can_a", "hand_l"), ("can_b", "hand_r")):
        pb = theo.pose.bones[hb]; pos = theo.matrix_world @ (pb.head + (pb.tail - pb.head) * 0.55)
        cn = ch.soda_can(nm, can_m, can_b); cn.location = pos + Vector((0, 0, 0.02))
    ch.face(theo, {"fx_smile": 0.9, "fx_brow_up_L": 0.6, "fx_brow_up_R": 0.6, "exp_smirk": 0.2})
    cheek_look(theo, 0, -3)
    # --- Jules: us. Seen from behind on the stairs, a little slumped.
    jules = ch.load_char("jules"); ch.set_action(jules, "jules_idle_relaxed", 40); ch.freeze(jules)
    ch.place(jules, (6.6, 3.5, -9.35), 188)
    ch.rot_bone(jules, "spine_02", "x", 4); cheek_look(jules, -22, 2)
    cam = [float(v) for v in os.environ.get("CAM", "9.9,5.7,-5.6,5.6,4.3,-12.2,28").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])
    return dict(mara=mara, theo=theo, jules=jules)

def shot_p6():
    build_set(with_bus=False, with_street_couch=False)
    light_late_golden()
    cp = couch("couch_jam", (7.2, 4.0, -10.15), (18, 0, 7))
    bpy.context.view_layer.update()
    # Jules (right) and Mara (left) both shove from the stairs: "Pivot. PIVOT!"
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j)
    ch.place(j, (7.66, 3.04, -8.95), 176)
    for b, d in (("spine_01", 14), ("spine_02", 14), ("spine_03", 10)): ch.rot_bone(j, b, "x", d)
    cheek_look(j, -25, 8)
    ch.apply_finger_pose(j, "jules_grip_l", "l"); ch.apply_finger_pose(j, "jules_grip_r", "r")
    ch.ik(j, "lowerarm_l", cw(cp, 0.2, 0.36, 0.5), j.matrix_world @ Vector((0.9, -0.9, 1.0)), name="jl")
    ch.ik(j, "lowerarm_r", cw(cp, 0.95, 0.36, 0.5), j.matrix_world @ Vector((-0.9, -0.9, 1.0)), name="jr")
    ch.face(j, {"fx_squint_L": 0.8, "fx_squint_R": 0.8, "fx_press": 0.6, "fx_brow_down_L": 0.7, "fx_brow_down_R": 0.7, "exp_worried": 0.35})
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle", 30); ch.freeze(m)
    ch.place(m, (6.72, 3.04, -8.9), 184)
    for b, d in (("spine_01", 12), ("spine_02", 12), ("spine_03", 8)): ch.rot_bone(m, b, "x", d)
    cheek_look(m, 30, 4)
    ch.apply_finger_pose(m, "mara_grip_l", "l"); ch.apply_finger_pose(m, "mara_grip_r", "r")
    ch.ik(m, "lowerarm_l", cw(cp, -0.95, 0.36, 0.5), m.matrix_world @ Vector((0.9, -0.9, 1.0)), name="ml")
    ch.ik(m, "lowerarm_r", cw(cp, -0.2, 0.36, 0.5), m.matrix_world @ Vector((-0.9, -0.9, 1.0)), name="mr")
    ch.face(m, {"exp_shock": 0.5, "fx_jaw_open": 0.9, "fx_brow_up_L": 0.8, "fx_brow_up_R": 0.8, "fx_squint_L": 0.3})
    cam = [float(v) for v in os.environ.get("CAM", "9.5,3.1,-4.9,7.1,4.1,-10.2,28").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], roll_deg=-7)
    return dict(jules=j, mara=m)

def face_cam(rig, yaw_off=25.0, dist=0.85, lens=70, up=0.0, fstop=2.8):
    """tight face camera in the lit set: in front of the rig (rig-local -Y), turned yaw_off degrees about up (+ = toward the character's left)"""
    bpy.context.view_layer.update()
    hb = rig.pose.bones["head"]; hp = rig.matrix_world @ (hb.head + (hb.tail - hb.head) * 0.45)
    fwd = rig.matrix_world.to_3x3() @ Vector((0, -1, 0)); fwd.z = 0; fwd.normalize()
    a = math.radians(yaw_off); d = Vector((fwd.x * math.cos(a) - fwd.y * math.sin(a), fwd.x * math.sin(a) + fwd.y * math.cos(a), 0))
    camp = hp + d * dist + Vector((0, 0, up))
    camera((0, 0, 0), (0, 1, 0), lens=lens)
    c = bpy.context.scene.camera; c.location = camp; c.rotation_euler = (hp - camp).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.use_dof = True; c.data.dof.focus_distance = dist; c.data.dof.aperture_fstop = fstop
    kp = camp + Vector((0, 0, 0.5)); add_area("FaceKey", (kp.x, kp.z, -kp.y), (hp.x, hp.z, -hp.y), 30, 0.8, C("#FFD6A6"))

def _hide_couch(name):
    for o in bpy.data.objects:
        if o.parent is not None and o.parent.name == name: o.hide_render = True

def shot_p6m():
    r = shot_p6(); _hide_couch("couch_jam"); m = r["mara"]
    ch.rot_bone(m, "spine_03", "x", -10); ch.rot_bone(m, "head", "x", -float(os.environ.get("HUP", 28)))
    ch.face(m, {"exp_shock": 0.2, "fx_jaw_open": 1.0, "fx_brow_down_L": 0.9, "fx_brow_down_R": 0.9, "fx_squint_L": 0.4, "fx_squint_R": 0.4, "fx_sneer": 0.3})
    face_cam(m, float(os.environ.get("FYAW", 30)), 0.85, up=-0.12)

def shot_p6j():
    r = shot_p6(); _hide_couch("couch_jam"); j = r["jules"]
    ch.rot_bone(j, "spine_03", "x", -10); ch.rot_bone(j, "head", "x", -float(os.environ.get("HUP", 30)))
    ch.face(j, {"fx_squint_L": 0.9, "fx_squint_R": 0.9, "fx_jaw_open": 0.45, "fx_brow_inner_up": 0.8, "exp_worried": 0.6, "fx_frown": 0.3})
    face_cam(j, float(os.environ.get("FYAW", -25)), 0.85, up=-0.12)

def shot_p6face():
    mats()
    light_late_golden()
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j)
    ch.place(j, (0, 0, 0), 0)
    pb = j.pose.bones["head"]; pb.scale = (1.6, 1.6, 1.6)
    ch.face(j, {"exp_shock": 0.9, "fx_eye_wide_L": 0.8, "fx_eye_wide_R": 0.8, "fx_jaw_open": 0.7, "fx_brow_up_L": 0.9, "fx_brow_up_R": 0.9})
    bpy.context.view_layer.update()
    hp = j.matrix_world @ j.pose.bones["head"].head
    camera((0, 0, 0), (0, 1, 0), lens=60)   # placeholder, positioned just below
    cam = bpy.context.scene.camera
    tz = hp.z + 0.02; cam.location = Vector((hp.x + 0.45, hp.y - 1.6, tz + 0.02)); d = Vector((hp.x, hp.y, tz)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 85

# ================================================================ ROUND 2 (Dec 5 PM): panels 2,3,4,5,7, a new panel 6, the last-bus-stop beat
def hand_pos(rig, side, along=0.55):
    bpy.context.view_layer.update()
    pb = rig.pose.bones["hand_" + side]; return rig.matrix_world @ (pb.head + (pb.tail - pb.head) * along)

def duffel(name, pos):
    m = mat("duffel", C("#33406A"), 0.8)
    b = cyl(name, (0, 0, 0), 0.15, 0.58, m, "x", 18); b.location = pos
    for dx in (-0.16, 0.16):
        s = cyl(name + f"_band{dx}", (0, 0, 0), 0.155, 0.05, M["coral"], "x", 18); s.parent = b; s.location = Vector((dx, 0, 0))
    h = box(name + "_handle", (0, 0, 0), (0.30, 0.16, 0.03), M["dark"]); h.parent = b; h.location = Vector((0, 0, 0.19))
    return b

def basket(name, pos, yaw=0.0):
    """round wicker laundry basket: oval tub, two wicker tones in woven rings, thick rolled rim, two handle loops, clothes piled up"""
    par = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(par)
    w1 = mat("wicker", C("#D9B27A"), 0.9); w2 = mat("wicker2", C("#A87E48"), 0.9); rim = mat("wicker_rim", C("#8E6436"), 0.8)
    def T(n, z, R_, r_, m):
        bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r_, major_segments=40, minor_segments=8, location=(0, 0, 0))
        o = bpy.context.active_object; o.name = f"{name}_{n}"; o.data.materials.append(m); o.parent = par
        o.location = Vector((0, 0, z)); o.scale = (1.0, 0.68, 1.0); bpy.ops.object.shade_smooth(); return o
    tub = cyl(name + "_tub", (0, 0, 0), 0.23, 0.28, w2, "y", 40, r2=0.29); tub.parent = par; tub.location = Vector((0, 0, 0.14)); tub.scale = (1.0, 0.68, 1.0)
    for k_ in range(6): T(f"ring{k_}", 0.03 + k_ * 0.045, 0.268 + k_ * 0.006, 0.022, w1 if k_ % 2 == 0 else w2)
    T("rim", 0.3, 0.305, 0.034, rim)
    for sx_ in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.014, major_segments=20, minor_segments=6, location=(0, 0, 0))
        h = bpy.context.active_object; h.data.materials.append(rim); h.parent = par; h.location = Vector((0.33 * sx_, 0, 0.3)); h.rotation_euler = (math.radians(90), 0, 0)
    cols = ["#F2EDE0", "#5A8FD8", "#FF3D6B", "#9AD06A", "#FFCC40", "#C9B8E8"]
    for i in range(7):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.12, location=(0, 0, 0))
        o = bpy.context.active_object; o.scale = (1.3, 0.85, 0.55); o.parent = par; bpy.ops.object.shade_smooth()
        o.location = Vector(((i % 4 - 1.5) * 0.11, ((i // 4) - 0.5) * 0.12, 0.31 + (i % 3) * 0.025))
        o.data.materials.append(mat(f"cloth{i}", C(cols[i % 6]), 0.95))
    sleeve = cyl(name + "_sleeve", (0, 0, 0), 0.035, 0.3, mat("sleeve", C("#5A8FD8"), 0.95), "x", 10); sleeve.parent = par
    sleeve.location = Vector((0.2, -0.17, 0.22)); sleeve.rotation_euler = (0, math.radians(-55), math.radians(-20))
    t = quad(name + "_tag", (0, 0, 0), 0.2, 0.05, M["s_basket_tag"], "z+"); t.parent = par; t.location = Vector((0.0, -0.205, 0.16))
    par.location = pos; par.rotation_euler = (0, 0, math.radians(yaw))
    return par

def point_index(rig, side):
    """grip pose already applied: straighten the index finger (a pointing / tapping hand)"""
    for b in ("index_01_", "index_02_", "index_03_"):
        pb = rig.pose.bones[b + side]; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()

def look_cam(camp, target, lens, fstop=None, focus=None):
    camera((0, 0, 0), (0, 1, 0), lens=lens)
    c = bpy.context.scene.camera; c.location = camp; c.rotation_euler = (target - camp).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        c.data.dof.use_dof = True; c.data.dof.focus_distance = focus or (target - camp).length; c.data.dof.aperture_fstop = fstop
    return c

def face_to(obj, target, tilt_deg=0.0):
    """turn a picture quad (faces game z+ = Blender -Y) so it faces `target` (Blender coords)"""
    d = obj.location - target
    q = d.to_track_quat("Y", "Z"); obj.rotation_euler = q.to_euler()
    if tilt_deg: obj.rotation_euler.rotate_axis("X", math.radians(tilt_deg))

def street_couch(rot_yaw=40.0, sign_cam=None, sign_x=0.38):
    cp = couch("couch_street", (3.0, 0.0, -1.4), (0, rot_yaw, 0))
    bpy.context.view_layer.update()
    s = quad("free_sign", (0, 0, 0), 0.62, 0.44, M["s_free"], "z+"); s.pass_index = 20
    s.location = cw(cp, sign_x, 0.86, 0.12)
    if sign_cam is not None: face_to(s, sign_cam, -14)
    return cp, s

def shot_p2():
    """Feet on the curb: the couch and its FREE sign first, Jules stepping off the bus behind it, bag in hand"""
    build_set(bus_at=-2.0, with_bus=True, with_street_couch=False)
    light_golden()
    camg = (6.6, 0.62, -0.55)
    for n_ in ("bench", "bench_l1", "bench_l2", "bin"): bpy.data.objects[n_].hide_render = True
    cp, s = street_couch(40, g(camg), sign_x=float(os.environ.get("SIGNX", -0.05)))
    j = ch.load_char("jules"); ch.set_action(j, "jules_walk", 14); ch.freeze(j); ch.place(j, (-4.3, 0.02, 0.95), 152)
    cheek_look(j, -22, 4)
    ch.apply_finger_pose(j, "jules_grip_r", "r")
    ch.reach(j, "r", Vector((0.05, 0.0, -1.0)), 0.96, 0.2)
    hp = hand_pos(j, "r"); duffel("bag", hp + Vector((0, 0, -0.2)))
    ch.face(j, {"fx_smile": 0.35, "fx_brow_up_L": 0.25})
    cam = [float(v) for v in os.environ.get("CAM", "%s,%s,%s,-4.4,1.25,0.45,35" % camg).split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(4.0, 5.6))

def shot_p3a():
    """the quest sign, tight"""
    build_set(bus_at=-2.0, with_bus=True, with_street_couch=False)
    light_golden()
    cp = couch("couch_street", (3.0, 0.0, -1.4), (0, 40, 0)); bpy.context.view_layer.update()
    s = quad("free_sign", (0, 0, 0), 0.62, 0.44, M["s_free"], "z+"); s.pass_index = 20; s.location = cw(cp, 0.38, 0.86, 0.12)
    n = cp.matrix_world.to_3x3() @ Vector((0.0, -1.0, 0.0))        # couch front (game +z) in Blender
    camp = s.location + n * 0.95 + Vector((0.18, 0, 0.16))
    face_to(s, camp, -14)
    camera((0, 0, 0), (0, 1, 0), lens=50)
    c = bpy.context.scene.camera; c.location = camp; c.rotation_euler = (s.location - camp).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.use_dof = True; c.data.dof.focus_distance = (s.location - camp).length; c.data.dof.aperture_fstop = 2.8

def shot_p3b():
    """the stamp on the back cushion: PROPERTY OF HARBOR COMMUNITY COLLEGE"""
    build_set(bus_at=-2.0, with_bus=True, with_street_couch=False)
    light_golden()
    cp = couch("couch_street", (3.0, 0.0, -1.4), (0, 40, 0)); bpy.context.view_layer.update()
    st = cw(cp, 0.0, 0.86, -0.09)
    camp = cw(cp, 0.06, 1.28, 0.78)
    camera((0, 0, 0), (0, 1, 0), lens=45)
    c = bpy.context.scene.camera; c.location = camp; c.rotation_euler = (st - camp).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.use_dof = True; c.data.dof.focus_distance = (st - camp).length; c.data.dof.aperture_fstop = 3.2

def shot_p4():
    """It's hideous. ...It's perfect. First good close-up of Jules, golden key, soft background"""
    build_set(bus_at=-13.0, with_bus=False, with_street_couch=True)
    light_golden()
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (5.6, 0.1, -0.2), -114)
    cheek_look(j, 6, 7)
    ch.face(j, {"exp_smirk": 0.75, "fx_smile_L": 0.35, "fx_brow_up_L": 0.35, "fx_squint_R": 0.15})
    bpy.context.view_layer.update()
    hp = j.matrix_world @ j.pose.bones["head"].head + Vector((0, 0, 0.09))
    f = Vector((math.sin(math.radians(-114)), -math.cos(math.radians(-114)), 0)) * -1      # game facing -> Blender (x, -z)
    f = Vector((math.sin(math.radians(-114)), 0, 0)); f = Vector((-0.914, 0.407, 0)).normalized()   # facing (game -0.914, -0.407) -> Blender (x, -z)
    side = Vector((-f.y, f.x, 0))
    camp = hp + f * 1.65 + side * 0.55 + Vector((0, 0, -0.04))
    camera((0, 0, 0), (0, 1, 0), lens=85)
    c = bpy.context.scene.camera; c.location = camp; c.rotation_euler = (hp + Vector((0, 0, -0.06)) - camp).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.use_dof = True; c.data.dof.focus_distance = (hp - camp).length; c.data.dof.aperture_fstop = 2.0
    add_area("FaceBounce", (6.6, 0.4, 0.6), (5.6, 1.6, -0.2), 40, 1.5, C("#FFD8A8"))

def shot_p5():
    """Mara in the laundromat doorway with a basket; over Jules's shoulder"""
    build_set(bus_at=-13.0, with_bus=False, with_street_couch=True)
    light_golden()
    for n_ in ("cart", "cart2"): bpy.data.objects[n_].hide_render = True
    add_area("LaundryDoorGlow", (-3.9, 1.9, -5.2), (-3.9, 1.3, -3.0), 160, 1.2, C("#FFC27A"))
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (-3.85, 0.1, -3.62), 14)
    ch.rot_bone(m, "spine_02", "z", 6); cheek_look(m, 10, 3); ch.rot_bone(m, "head", "y", -7)
    ch.apply_finger_pose(m, "mara_grip_l", "l"); ch.apply_finger_pose(m, "mara_grip_r", "r")
    bpy.context.view_layer.update()
    R = m.matrix_world.to_3x3(); pel = m.matrix_world @ m.pose.bones["pelvis"].head
    bpos = pel + R @ Vector((0.0, -0.36, 0.02))
    b = basket("basket", bpos - Vector((0, 0, 0.12)), 14)
    for side, sx in (("l", 1), ("r", -1)):
        ch.ik(m, "lowerarm_" + side, bpos + R @ Vector((0.27 * sx, 0.0, 0.0)), pel + R @ Vector((0.7 * sx, 0.2, 0.1)), name="mb_" + side)
    ch.face(m, {"exp_smirk": 0.7, "fx_brow_up_R": 0.6, "fx_smile_L": 0.3})
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (-2.45, 0.1, -1.45), -150)
    cheek_look(j, 6, -3)
    cam = [float(v) for v in os.environ.get("CAM", "-0.85,1.62,-1.15,-3.75,1.3,-3.55,40").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(3.6, 4.0))

def shot_p6b():
    """Pivot. PIVOT! v2: seen from up the stairs and high, so both faces read in the panel"""
    build_set(with_bus=False, with_street_couch=False)
    light_late_golden()
    add_area("FaceFillP6", (10.5, 6.0, -12.0), (7.2, 4.4, -9.0), 120, 3.0, C("#FFD2A0"))
    cp = couch("couch_jam", (7.2, 4.0, -10.15), (18, 0, 7)); bpy.context.view_layer.update()
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j); ch.place(j, (6.72, 3.17, -9.25), 182)
    for b_, d in (("spine_01", 14), ("spine_02", 14), ("spine_03", 10)): ch.rot_bone(j, b_, "x", d)
    cheek_look(j, -30, 4)
    ch.apply_finger_pose(j, "jules_grip_l", "l"); ch.apply_finger_pose(j, "jules_grip_r", "r")
    ch.ik(j, "lowerarm_l", cw(cp, -0.2, 0.36, 0.5), j.matrix_world @ Vector((0.9, -0.9, 1.0)), name="jl")
    ch.ik(j, "lowerarm_r", cw(cp, -0.95, 0.36, 0.5), j.matrix_world @ Vector((-0.9, -0.9, 1.0)), name="jr")
    ch.face(j, {"fx_squint_L": 0.9, "fx_squint_R": 0.9, "fx_press": 0.3, "fx_jaw_open": 0.35, "fx_brow_down_L": 0.8, "fx_brow_down_R": 0.8, "exp_worried": 0.5, "fx_sneer": 0.3})
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle", 30); ch.freeze(m); ch.place(m, (7.66, 2.95, -8.75), 176)
    for b_, d in (("spine_01", 12), ("spine_02", 12), ("spine_03", 8)): ch.rot_bone(m, b_, "x", d)
    cheek_look(m, -48, -4)
    ch.apply_finger_pose(m, "mara_grip_l", "l"); ch.apply_finger_pose(m, "mara_grip_r", "r")
    ch.ik(m, "lowerarm_l", cw(cp, 0.95, 0.36, 0.5), m.matrix_world @ Vector((0.9, -0.9, 1.0)), name="ml")
    ch.ik(m, "lowerarm_r", cw(cp, 0.2, 0.36, 0.5), m.matrix_world @ Vector((-0.9, -0.9, 1.0)), name="mr")
    ch.face(m, {"exp_shock": 0.3, "fx_jaw_open": 1.0, "fx_brow_down_L": 0.7, "fx_brow_down_R": 0.7, "fx_squint_L": 0.35, "fx_squint_R": 0.35})
    cam = [float(v) for v in os.environ.get("CAM", "11.4,4.75,-9.1,7.2,4.3,-9.3,45").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], roll_deg=-6)

def shot_p7():
    """Ambrosia: Theo in the 3A doorway, two cream sodas up like trophies; low from the landing, the couch's back in the foreground"""
    build_set(with_bus=False, with_street_couch=False)
    light_evening()
    cp = couch("couch_landing", (7.2, 3.62, -11.2), (4, 4, 13)); bpy.context.view_layer.update()
    bpy.data.objects["door3a"].hide_render = True
    quad("door3a_open", (7.2, 3.5 + 1.05, -13.9), 1.1, 2.1, mat("door_open", C("#FFC27A"), 1.0, emit=C("#FFB566"), emit_strength=3.0), "z+")
    box("door3a_swung", (6.66, 3.5 + 1.05, -13.35), (0.06, 2.1, 1.05), M["door_gold"])
    t = ch.load_char("theo"); ch.set_action(t, "theo_idle", 30); ch.freeze(t); ch.place(t, (7.2, 3.5, -13.55), 8)
    ch.rot_bone(t, "spine_03", "x", -6)
    ch.apply_finger_pose(t, "theo_grip_l", "l"); ch.apply_finger_pose(t, "theo_grip_r", "r")
    ch.reach(t, "l", Vector((0.45, 0.15, 1.0)), 0.92, -0.2); ch.reach(t, "r", Vector((-0.45, 0.15, 1.0)), 0.92, -0.2)
    can_m = mat("can_cream", C("#F2E2B2"), 0.35, metal=0.2); can_b = mat("can_band", C("#FFCC40"), 0.35, emit=C("#FFCC40"), emit_strength=0.15)
    for nm, sd in (("can_a", "l"), ("can_b", "r")):
        cn = ch.soda_can(nm, can_m, can_b); cn.location = hand_pos(t, sd, 0.6) + Vector((0, 0, 0.05))
    ch.face(t, {"fx_brow_down_L": 0.7, "fx_brow_down_R": 0.7, "fx_jaw_open": 0.55, "fx_eye_wide_L": 0.5, "fx_eye_wide_R": 0.5, "exp_smirk": 0.25})
    cheek_look(t, 0, -9)
    add_area("TheoFront", (7.9, 4.6, -10.4), (7.2, 5.0, -13.5), 140, 2.0, C("#FFD8B0"))
    cam = [float(v) for v in os.environ.get("CAM", "7.55,5.05,-11.05,7.2,4.92,-13.6,30").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

# ---------------------------------------------------------------- the last-bus-stop beat
def night_bus():
    """round 3: the bus at night is a dim ochre body, not a lemon; its windows are low warm glow, not cyan light boxes"""
    for key, base, rough in (("bus_y", "#7C6630", 0.65),):
        n = M[key].node_tree.nodes["Principled BSDF"]; n.inputs["Base Color"].default_value = tuple(C(base))[:3] + (1.0,); n.inputs["Roughness"].default_value = rough
    n = M["bus_win"].node_tree.nodes["Principled BSDF"]; n.inputs["Base Color"].default_value = tuple(C("#34405C"))[:3] + (1.0,)
    n.inputs["Emission Color"].default_value = tuple(C("#FFC98A"))[:3] + (1.0,); n.inputs["Emission Strength"].default_value = 0.14

def light_lastbus(shelter=True, bus_interior=False, headlights=None):
    light_night(); night_bus()
    if shelter:
        add_area("ShelterTube", (-13.0, 2.42, -2.2), (-13.0, 0.0, -2.0), 55, 1.4, C("#E2F2FF"), "RECTANGLE")
        box("shelter_tube", (-13.0, 2.47, -2.0), (2.6, 0.05, 0.08), mat("tube", C("#FFFFFF"), 0.5, emit=C("#E8F6FF"), emit_strength=3.0))
    if headlights is not None:
        for k, (p, t) in enumerate(headlights):
            add_area(f"Head{k}", p, t, 180, 0.35, C("#FFF0D0"))

def timetable():
    quad("timetable", (-14.79, 1.45, -2.1), 0.75, 0.52, M["s_timetable"], "x+")

def sit(rig, deg=86):
    for s_ in ("l", "r"):
        ch.rot_bone(rig, "thigh_" + s_, "x", deg); ch.rot_bone(rig, "calf_" + s_, "x", -deg)

def shot_lb_bg():
    build_set(with_bus=False, with_street_couch=False)
    light_lastbus(); timetable()
    cam = [float(v) for v in os.environ.get("CAM", "-23.5,1.65,4.2,-9.0,2.4,-3.0,28").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lb2():
    """The bus pulls in, headlights, door open; Mara and Jules at the curb. GUS (off): 'Harbor loop. Sit anywhere.'"""
    build_set(bus_at=-10.6, with_bus=True, with_street_couch=False)
    bpy.data.objects["bus_door"].hide_render = True
    light_lastbus(headlights=[((-6.0, 0.95, 1.8), (6.0, 0.0, 0.5)), ((-6.0, 0.95, 3.4), (6.0, 0.0, 3.0))])
    for k, z in enumerate((1.75, 3.45)):
        cyl(f"headlamp{k}", (-6.08, 0.95, z), 0.13, 0.06, mat("lamp_hot", C("#FFFFFF"), 0.3, emit=C("#FFF4DC"), emit_strength=30.0), "x", 16)
    box("bus_inside", (-13.0, 1.35, 2.6), (1.0, 1.8, 2.2), mat("bus_in", C("#FFE6C2"), 0.8, emit=C("#FFD9A6"), emit_strength=0.45))
    timetable()
    quad("rider_counter", (-12.35, 1.38, 1.30), 0.16, 0.12, M["s_counter0"], "z-")
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle", 30); ch.freeze(m); ch.place(m, (-12.6, 0.1, 0.15), 30)
    cheek_look(m, 0, -4); ch.face(m, {"fx_smile": 0.25})
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (-11.7, 0.1, -0.15), -15)
    cheek_look(j, 0, 2)
    cam = [float(v) for v in os.environ.get("CAM", "-16.6,1.7,-1.4,-12.4,1.4,0.9,32").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lb3():
    """insert: the dead rider counter by the door. 'Beeps, then nothing.'"""
    build_set(bus_at=-10.6, with_bus=True, with_street_couch=False, extras=False)
    bpy.data.objects["bus_door"].hide_render = True
    light_lastbus()
    box("bus_inside", (-13.0, 1.35, 2.6), (1.0, 1.8, 2.2), mat("bus_in", C("#FFE6C2"), 0.8, emit=C("#FFD9A6"), emit_strength=0.3))
    box("counter_box", (-12.35, 1.38, 1.33), (0.22, 0.17, 0.06), M["dark"])
    q = quad("rider_counter", (-12.35, 1.38, 1.295), 0.16, 0.12, M["s_counter0"], "z-")
    tp = g(-12.35, 1.38, 1.295)
    camera((0, 0, 0), (0, 1, 0), lens=60)
    c = bpy.context.scene.camera; c.location = g(-12.05, 1.70, 0.72); c.rotation_euler = (tp - c.location).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.use_dof = True; c.data.dof.focus_distance = (tp - c.location).length; c.data.dof.aperture_fstop = 2.4

def bus_open(name, loc_g, skip_near=()):
    """the bus with a see-through window band and a simple lit interior (for the window shot)"""
    par = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(par)
    def P(n, c, s, m, bev=0.03):
        o = box(f"{name}_{n}", (0, 0, 0), s, m, bevel=bev); o.location = Vector((c[0], -c[2], c[1])); o.parent = par; return o
    P("floor", (0, 0.62, 0), (9.0, 0.08, 2.4), M["dark"])
    for sz_ in (-1.22, 1.22): P(f"side{sz_}", (0, 0.97, sz_), (9.0, 1.3, 0.06), M["bus_y"])
    for sx in (-4.47, 4.47): P(f"end{sx}", (sx, 1.6, 0), (0.06, 2.6, 2.5), M["bus_y"])
    P("roof", (0, 2.65, 0), (9.0, 0.5, 2.5), M["bus_y"], 0.1)
    P("stripe", (0, 0.9, -1.26), (9.04, 0.12, 0.03), M["pink"], 0.0)
    for sx in (-3.9, -2.0, 0.0, 2.0, 3.9):
        for sz_ in (-1.22, 1.22):
            if sz_ < 0 and sx in skip_near: continue
            P(f"pillar{sx}{sz_}", (sx, 2.0, sz_), (0.12, 0.76, 0.07), M["bus_y"], 0.0)
    glass = bpy.data.materials.new("busglass"); glass.use_nodes = True
    bsdf = glass.node_tree.nodes["Principled BSDF"]; bsdf.inputs["Base Color"].default_value = (0.75, 0.9, 1.0, 1)
    bsdf.inputs["Roughness"].default_value = 0.04; bsdf.inputs["Transmission Weight"].default_value = 1.0; bsdf.inputs["IOR"].default_value = 1.2
    for sz_ in (-1.235, 1.235): P(f"glass{sz_}", (0, 2.0, sz_), (9.0, 0.76, 0.01), glass, 0.0)
    seat = mat("seat", C("#3C6FB8"), 0.85)
    for sx in (-3.0, -1.6, -0.2, 1.2, 2.6):
        for sz_ in (-0.7, 0.7):
            P(f"seat{sx}{sz_}", (sx, 1.05, sz_), (0.48, 0.1, 0.9), seat); P(f"back{sx}{sz_}", (sx - 0.26, 1.35, sz_), (0.08, 0.6, 0.9), seat)
    P("lightstrip", (0, 2.38, 0), (8.6, 0.03, 0.18), mat("busstrip", C("#FFFFFF"), 0.5, emit=C("#FFE8C8"), emit_strength=2.2), 0.0)
    par.location = g(loc_g)
    return par

def lb4_scene(variant="a"):
    build_set(with_bus=False, with_street_couch=False)
    light_night(); night_bus()
    bo = bus_open("busO", (-2.0, 0.0, 2.6), skip_near=(0.0, 2.0))       # no pillar between the camera and the heads
    add_area("BusCabin", (-2.0, 2.35, 2.6), (-2.0, 0.6, 2.6), 16, 3.0, C("#FFE2BC"), "RECTANGLE")
    add_area("WindowKey", (-0.6, 2.2, 0.6), (-1.25, 1.9, 1.95), 22, 0.6, C("#FFB46A"))
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (-1.25, 0.52, 1.95), 90)
    sit(m); ch.rot_bone(m, "spine_02", "x", -4)
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 40); ch.freeze(j); ch.place(j, (-0.15, 0.45, 3.45), 90)
    sit(j)
    if variant == "a":
        cheek_look(m, 50, -2); ch.face(m, {"fx_smile": 0.3, "blink_L": 0.25, "blink_R": 0.25, "fx_brow_inner_up": 0.2})
        cheek_look(j, 8, -2); ch.face(j, {"fx_smile": 0.2})
    else:   # 'Keep doing that': Mara's head tips to the glass, eyes shut; Jules glances over at her
        cheek_look(m, 62, 6); ch.rot_bone(m, "head", "y", 12); ch.rot_bone(m, "spine_03", "y", 5)
        ch.face(m, {"fx_smile": 0.55, "blink_L": 1.0, "blink_R": 1.0, "fx_brow_inner_up": 0.3})
        cheek_look(j, 38, 4); ch.face(j, {"fx_smile_L": 0.45, "fx_brow_up_L": 0.35})
    bpy.context.view_layer.update()
    for r_ in (m, j): print("HEADPOS", r_.name, tuple(round(v, 2) for v in (r_.matrix_world @ r_.pose.bones["head"].head)))
    return m, j

def shot_lb4():
    """quiet hold: through the bus window, Mara looks out at the town, Jules one row up, both heads clear of each other and of the pillars"""
    lb4_scene("a")
    cam = [float(v) for v in os.environ.get("CAM", "0.9,2.0,-1.3,-0.75,1.95,2.6,40").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lb4b():
    lb4_scene("b")
    cam = [float(v) for v in os.environ.get("CAM", "0.45,1.95,-0.6,-0.8,1.92,2.55,58").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(3.1, 4.0))

# ================================================================ round 3: acting beats
def shot_dh():
    """hand close-up: Jules hikes the duffel strap, bag swinging; the bus and curb soft behind"""
    build_set(bus_at=-2.0, with_bus=True, with_street_couch=False)
    light_golden()
    for n_ in ("bench", "bench_l1", "bench_l2", "bin"): bpy.data.objects[n_].hide_render = True
    street_couch(40, None)
    j = ch.load_char("jules"); ch.set_action(j, "jules_walk", 22); ch.freeze(j); ch.place(j, (-4.3, 0.02, 0.95), 152)
    ch.apply_finger_pose(j, "jules_grip_r", "r")
    ch.reach(j, "r", Vector((0.35, -0.35, -1.0)), 0.9, 0.25)
    hp = hand_pos(j, "r")
    fwd = Vector((math.sin(math.radians(152)), -math.cos(math.radians(152)), 0))
    side = Vector((-fwd.y, fwd.x, 0))
    camp = hp + fwd * 1.25 + side * 0.55 + Vector((0, 0, 0.05))
    vd = (hp - camp); ang = math.atan2(vd.y, vd.x) + math.pi / 2
    b = duffel("bag", hp + Vector((0.0, 0.0, -0.21))); b.rotation_euler = (math.radians(-12), 0, ang)    # swinging: tilted off level
    look_cam(camp, hp + Vector((0, 0, -0.16)), 40, fstop=2.8)
    add_area("HandKey", (camp.x, camp.z + 0.6, -camp.y), (hp.x, hp.z, -hp.y), 25, 0.8, C("#FFD6A6"))

def shot_p4r():
    """reaction before the line: Jules clocks the couch, eyes wide, head back; wider than p4 so the pose change reads"""
    build_set(bus_at=-13.0, with_bus=False, with_street_couch=True)
    light_golden()
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 40); ch.freeze(j); ch.place(j, (5.6, 0.1, -0.2), -108)
    cheek_look(j, 2, 14); ch.rot_bone(j, "spine_03", "x", -3)
    ch.face(j, {"blink_L": 0.6, "blink_R": 0.6, "fx_brow_inner_up": 0.35, "fx_brow_up_L": 0.2, "fx_press": 0.15})
    bpy.context.view_layer.update()
    hp = j.matrix_world @ j.pose.bones["head"].head + Vector((0, 0, 0.0))
    f = Vector((-0.914, 0.407, 0)).normalized(); side = Vector((-f.y, f.x, 0))
    camp = hp + f * 2.3 + side * 0.75 + Vector((0, 0, -0.12))
    look_cam(camp, hp + Vector((0, 0, -0.22)), 60, fstop=4.0)
    add_area("FaceBounce", (6.6, 0.4, 0.6), (5.6, 1.6, -0.2), 40, 1.5, C("#FFD8A8"))

def mara_out(yaw=36.0, basket_hip=True):
    """Mara has stepped out of the doorway to the sidewalk, basket on her left hip, right hand on her hip"""
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (-3.5, 0.1, -2.9), yaw)
    ch.rot_bone(m, "spine_01", "y", 6)
    ch.apply_finger_pose(m, "mara_grip_l", "l"); ch.apply_finger_pose(m, "mara_grip_r", "r")
    bpy.context.view_layer.update()
    R = m.matrix_world.to_3x3(); pel = m.matrix_world @ m.pose.bones["pelvis"].head
    if basket_hip:
        bpos = pel + R @ Vector((0.36, -0.02, -0.12))
        basket("basket", bpos, yaw + 90)
        ch.ik(m, "lowerarm_l", bpos + Vector((0, 0, 0.26)) + R @ Vector((0.02, -0.16, 0)), pel + R @ Vector((0.8, 0.3, 0.3)), name="mbl")
    else:   # follow-through: the basket is down on the laundromat step, her left hand just off the rim
        bpos = m.matrix_world @ Vector((0.42, -0.1, 0.0)); bpos.z = 0.12
        basket("basket", bpos, yaw + 70)
        ch.ik(m, "lowerarm_l", pel + R @ Vector((0.28, -0.12, -0.38)), pel + R @ Vector((0.7, 0.4, 0.1)), name="mbl")
    ch.ik(m, "lowerarm_r", pel + R @ Vector((-0.2, -0.04, 0.06)), pel + R @ Vector((-0.75, 0.35, 0.25)), name="mbr")
    return m

def laundromat_scene():
    build_set(bus_at=-13.0, with_bus=False, with_street_couch=True)
    light_golden()
    for n_ in ("cart", "cart2"): bpy.data.objects[n_].hide_render = True
    add_area("LaundryDoorGlow", (-3.9, 1.9, -5.2), (-3.9, 1.3, -3.0), 160, 1.2, C("#FFC27A"))

def shot_p5b():
    """reverse, over Mara's shoulder: Jules holds up one finger. 'Bet you a latte.'"""
    laundromat_scene()
    m = mara_out(36); cheek_look(m, 0, 2)
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (-2.45, 0.1, -1.45), -144)
    cheek_look(j, 4, 4); ch.rot_bone(j, "spine_02", "y", -6)
    bpy.context.view_layer.update(); R = j.matrix_world.to_3x3(); sp = j.matrix_world @ j.pose.bones["spine_03"].head
    ch.apply_finger_pose(j, "jules_grip_l", "l")
    ch.ik(j, "lowerarm_l", sp + R @ Vector((0.12, -0.46, 0.02)), sp + R @ Vector((0.5, 0.1, -0.5)), name="jbet"); point_index(j, "l")
    ch.rot_bone(j, "hand_l", "x", -25)
    ch.face(j, {"exp_smirk": 0.6, "fx_smile_R": 0.35, "fx_brow_up_L": 0.6, "fx_squint_R": 0.25})
    cam = [float(v) for v in os.environ.get("CAM", "-4.25,1.52,-3.3,-2.45,1.45,-1.45,42").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(2.55, 3.2))

def shot_p5c():
    """single on Mara, basket on her hip: 'Oh, you're on.'"""
    laundromat_scene()
    m = mara_out(36, basket_hip=False); cheek_look(m, -4, -3); ch.rot_bone(m, "head", "y", 9)
    ch.face(m, {"exp_smirk": 0.85, "fx_brow_up_L": 0.75, "fx_squint_R": 0.35, "fx_smile_L": 0.3})
    cam = [float(v) for v in os.environ.get("CAM", "-2.2,1.45,-1.3,-3.35,1.05,-2.95,26").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(1.45, 3.5))
    add_area("MaraKey", (-2.4, 2.3, -2.0), (-3.5, 1.4, -2.9), 45, 1.2, C("#FFD8A8"))

def shot_p6a():
    """anticipation insert: Mara's fingers dig into the couch fabric before the shove"""
    r = shot_p6(); m = r["mara"]
    bpy.context.view_layer.update()
    hp = hand_pos(m, "r"); hl = hand_pos(m, "l"); mid = (hp + hl) * 0.5
    cp = bpy.data.objects["couch_jam"]
    o0 = cw(cp, 0, 0, 0); n = (cw(cp, 0, 0, 1) - o0).normalized(); lf = (cw(cp, -1, 0, 0) - o0).normalized()
    camp = hp + n * 0.3 + lf * 0.85 + Vector((0, 0, 0.3))
    look_cam(camp, (hp * 0.7 + hl * 0.3), 38, fstop=3.2)
    add_area("GripKey", (camp.x, camp.z + 0.8, -camp.y), (hp.x, hp.z, -hp.y), 35, 0.8, C("#FFD2A0"))

def shot_p7b():
    """hand close-up on the landing: Theo passes the cream soda, Jules's hand comes up to take it"""
    build_set(with_bus=False, with_street_couch=False)
    light_evening()
    couch("couch_landing", (7.2, 3.62, -11.2), (4, 4, 13)); bpy.context.view_layer.update()
    bpy.data.objects["door3a"].hide_render = True
    quad("door3a_open", (7.2, 3.5 + 1.05, -13.9), 1.1, 2.1, mat("door_open", C("#FFC27A"), 1.0, emit=C("#FFB566"), emit_strength=3.0), "z+")
    H = g(7.2, 4.62, -13.02)
    t = ch.load_char("theo"); ch.set_action(t, "theo_idle", 30); ch.freeze(t); ch.place(t, (7.2, 3.5, -13.6), 0)
    ch.apply_finger_pose(t, "theo_grip_r", "r")
    ch.ik(t, "lowerarm_r", H + g(0.0, 0.0, -0.13) - g(0, 0, 0), g(6.6, 3.9, -13.4), name="tgive")
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j); ch.place(j, (7.12, 3.5, -12.45), 180)
    ch.apply_finger_pose(j, "jules_grip_l", "l")
    ch.ik(j, "lowerarm_l", H + g(0.0, 0.02, 0.12) - g(0, 0, 0), g(6.6, 3.9, -12.6), name="jtake")
    can_m = mat("can_cream", C("#F2E2B2"), 0.35, metal=0.2); can_b = mat("can_band", C("#FFCC40"), 0.35, emit=C("#FFCC40"), emit_strength=0.15)
    cn = ch.soda_can("can_a", can_m, can_b); cn.location = H + Vector((0, 0, -0.02))
    camp = g(8.08, 4.74, -13.0)
    look_cam(camp, H, 50, fstop=2.8)
    add_area("HandoffKey", (8.0, 5.6, -12.6), (7.2, 4.62, -13.0), 40, 1.0, C("#FFD8B0"))

def lb_curb(mara_yaw=0.0, jules=True):
    build_set(bus_at=-10.6, with_bus=True, with_street_couch=False, extras=False)
    bpy.data.objects["bus_door"].hide_render = True
    light_lastbus()
    box("bus_inside", (-13.0, 1.35, 2.6), (1.0, 1.8, 2.2), mat("bus_in", C("#FFE6C2"), 0.8, emit=C("#FFD9A6"), emit_strength=0.4))
    box("counter_box", (-12.35, 1.38, 1.33), (0.22, 0.17, 0.06), M["dark"])
    quad("rider_counter", (-12.35, 1.38, 1.295), 0.16, 0.12, M["s_counter0"], "z-")
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle", 30); ch.freeze(m); ch.place(m, (-12.72, 0.1, 0.6), mara_yaw)
    j = None
    if jules:
        j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (-11.7, 0.1, -0.15), -15)
    return m, j

def mara_tap(m, gap):
    """Mara's left index finger goes to the rider counter; gap = metres short of the glass"""
    ch.apply_finger_pose(m, "mara_grip_l", "l")
    tip = g(-12.35, 1.38, 1.29 - gap); sh = g(-12.55, 1.42, 0.62)
    d = (tip - sh).normalized(); wrist = tip - d * 0.17
    ch.ik(m, "lowerarm_l", wrist, g(-12.05, 0.95, 0.5), name="mtap"); point_index(m, "l")

def shot_lb2b():
    """anticipation: Mara's finger heads for the dead counter. 'See the rider counter by the door? Dead for weeks.'"""
    m, j = lb_curb(0.0, jules=False)
    mara_tap(m, 0.14); cheek_look(m, -18, 4); ch.face(m, {"exp_smirk": 0.5, "fx_brow_up_R": 0.5})
    cam = [float(v) for v in os.environ.get("CAM", "-13.6,1.6,-0.3,-12.4,1.3,1.25,36").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(1.85, 4.0))

def shot_lb3():
    """insert: the tap. BEEP, then 000. 'Beeps, then nothing.'"""
    m, j = lb_curb(0.0, jules=False)
    mara_tap(m, 0.005)
    tp = g(-12.35, 1.38, 1.295)
    look_cam(g(-11.98, 1.5, 0.72), tp + Vector((-0.04, 0, -0.02)), 50, fstop=2.4)

def shot_lb3b():
    """reaction: Mara turns her head to Jules, dead flat. 'It counts zero with confidence. Like the dean.'"""
    m, j = lb_curb(-8.0)
    cheek_look(m, 44, 2)
    ch.face(m, {"exp_deadpan": 0.9, "fx_brow_up_L": 0.35, "fx_press": 0.3})
    face_cam(m, 40, 1.0, lens=60, up=-0.02, fstop=2.8)

def shot_lb1b():
    """reaction: Jules stops short, caught out; hand to the back of his neck, sheepish half-smile"""
    build_set(with_bus=False, with_street_couch=False)
    light_lastbus(); timetable()
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (-12.4, 0.1, -2.45), -62)
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (-14.2, 0.1, -1.35), 70)
    cheek_look(j, 6, 8); ch.rot_bone(j, "head", "y", -9)
    ch.apply_finger_pose(j, "jules_grip_r", "r")
    bpy.context.view_layer.update()
    R = j.matrix_world.to_3x3(); hd = j.matrix_world @ j.pose.bones["head"].head
    ch.ik(j, "lowerarm_r", hd + R @ Vector((-0.07, 0.1, -0.06)), hd + R @ Vector((-0.6, -0.1, -0.35)), name="neck")
    ch.face(j, {"fx_smile_L": 0.5, "fx_brow_inner_up": 0.7, "blink_L": 0.2, "blink_R": 0.2, "fx_press": 0.2})
    face_cam(j, -28, 1.25, lens=50, up=-0.12, fstop=2.8)



# ================================================================ round 3b: the Chief of Staff panel list (24 + 18)
def hands_in_pocket(rig):
    """both hands in the hoodie's front pocket (kangaroo pocket): IK wrists to the belly"""
    bpy.context.view_layer.update(); R = rig.matrix_world.to_3x3(); sp = rig.matrix_world @ rig.pose.bones["spine_01"].head
    for side, sx in (("l", 1), ("r", -1)):
        ch.ik(rig, "lowerarm_" + side, sp + R @ Vector((0.05 * sx, -0.17, 0.08)), sp + R @ Vector((0.6 * sx, 0.35, 0.2)), name="pk" + side)

def shot_p1b():
    """MD2: Jules in the bus doorway, low; hand tightens on the rail, weight onto the front foot"""
    build_set(bus_at=-2.0, with_bus=True, with_street_couch=False)
    light_golden()
    for n_ in ("bench", "bench_l1", "bench_l2", "bin"): bpy.data.objects[n_].hide_render = True
    bpy.data.objects["bus_door"].hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith("tree1"): o.hide_render = True
    quad("door_recess", (-4.4, 1.2, 1.325), 1.0, 1.9, mat("recess", C("#4A3E5C"), 0.9, emit=C("#FFD9A6"), emit_strength=0.25), "z-")
    box("bus_step", (-4.4, 0.17, 1.18), (1.0, 0.3, 0.32), M["dark"])
    cyl("door_rail", (-4.86, 1.2, 1.2), 0.025, 1.7, mat("rail", C("#C9C2B8"), 0.3, metal=0.8), "y", 12)
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j); ch.place(j, (-4.42, 0.32, 1.12), 178)
    ch.rot_bone(j, "thigh_r", "x", -14); ch.rot_bone(j, "calf_r", "x", 10); ch.rot_bone(j, "spine_02", "x", 5)
    cheek_look(j, 10, 6)
    ch.apply_finger_pose(j, "jules_grip_l", "l")
    ch.ik(j, "lowerarm_l", g(-4.82, 1.3, 1.17), g(-4.9, 0.9, 0.7), name="rail")
    ch.apply_finger_pose(j, "jules_grip_r", "r"); ch.reach(j, "r", Vector((0.1, 0.0, -1.0)), 0.95, 0.2)
    duffel("bag", hand_pos(j, "r") + Vector((0, 0, -0.21)))
    ch.face(j, {"fx_press": 0.3, "fx_brow_up_L": 0.2})
    cam = [float(v) for v in os.environ.get("CAM", "-2.85,0.55,-0.45,-4.45,1.35,1.1,30").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(2.7, 4.0))

def shot_p3h():
    """MD4: hand insert, Jules's fingertips under the FREE sign's lettering"""
    build_set(bus_at=-2.0, with_bus=True, with_street_couch=False)
    light_golden()
    cp = couch("couch_street", (3.0, 0.0, -1.4), (0, 40, 0)); bpy.context.view_layer.update()
    s_ = quad("free_sign", (0, 0, 0), 0.62, 0.44, M["s_free"], "z+"); s_.pass_index = 20; s_.location = cw(cp, 0.38, 0.86, 0.12)
    n = cp.matrix_world.to_3x3() @ Vector((0.0, -1.0, 0.0)); rt = cp.matrix_world.to_3x3() @ Vector((1.0, 0.0, 0.0))
    camp = s_.location + n * 1.05 - rt * 0.3 + Vector((0, 0, 0.3))
    face_to(s_, camp, -14)
    jp = cw(cp, 0.9, 0.0, 0.62); dv = s_.location - jp; gy = math.degrees(math.atan2(dv.x, -dv.y))
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j); ch.place(j, (jp.x, 0.02, -jp.y), gy + 20)
    ch.rot_bone(j, "spine_02", "x", 12); cheek_look(j, 18, 22)
    ch.apply_finger_pose(j, "jules_grip_r", "r")
    tip = s_.location + n * 0.03 + Vector((0, 0, -0.17)); d_ = (tip - (j.matrix_world @ j.pose.bones["upperarm_r"].head)).normalized()
    ch.ik(j, "lowerarm_r", tip - d_ * 0.15, j.matrix_world @ Vector((-0.7, 0.2, 0.9)), name="signh"); point_index(j, "r")
    bpy.context.view_layer.update(); print("SIGNHAND", (hand_pos(j, "r") - tip).length, (j.matrix_world @ j.pose.bones["upperarm_r"].head - tip).length)
    for b in ("middle_01_r", "ring_01_r"):
        pb = j.pose.bones[b]; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0)
    look_cam(camp, s_.location + Vector((0, 0, -0.06)), 45, fstop=3.2)

def shot_p4h():
    """MD8: 'It's hideous.' Same lens as p4, mouth set flat"""
    shot_p4(); j = bpy.data.objects["jules"] if "jules" in bpy.data.objects else [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    ch.face(j, {"exp_smirk": 0.0, "fx_smile_L": 0.0, "fx_brow_up_L": 0.0, "fx_squint_R": 0.15, "fx_press": 0.6, "fx_frown": 0.35, "fx_brow_down_L": 0.45, "fx_brow_down_R": 0.45})
    cheek_look(j, -3, 2)

def shot_p5a():
    """MD10: before she speaks: Mara in the doorway, hands on the basket rim, eyes on the couch"""
    shot_p5(); m = [o for o in bpy.data.objects if o.type == "ARMATURE" and "mara" in o.name.lower()][0]
    ch.face(m, {"exp_smirk": 0.25, "fx_brow_up_R": 0.2, "fx_smile_L": 0.15, "fx_squint_L": 0.2})
    cheek_look(m, 18, 6)
    cam = [float(v) for v in os.environ.get("CAM", "-1.6,1.55,-1.6,-3.8,1.25,-3.6,58").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(3.0, 3.2))

def _rig(name):
    return [o for o in bpy.data.objects if o.type == "ARMATURE" and name in o.name.lower()][0]

def _couch_axes():
    cp = bpy.data.objects["couch_jam"]; o0 = cw(cp, 0, 0, 0)
    return cp, (cw(cp, 0, 0, 1) - o0).normalized(), (cw(cp, -1, 0, 0) - o0).normalized()

def shot_p6h():
    """MD15: the first heave: legs drive, necks strain, couch up an inch; side-on mid"""
    r = shot_p6(); j, m = r["jules"], r["mara"]
    cp = bpy.data.objects["couch_jam"]; cp.location.z += 0.05; cp.rotation_euler[0] += math.radians(-3)
    for rig in (j, m):
        ch.rot_bone(rig, "thigh_l", "x", 18); ch.rot_bone(rig, "calf_l", "x", -24); ch.rot_bone(rig, "spine_03", "x", -6)
    ch.face(j, {"fx_jaw_open": 0.3, "fx_press": 0.0, "fx_sneer": 0.4})
    ch.face(m, {"exp_shock": 0.0, "fx_jaw_open": 0.2, "fx_press": 0.6, "fx_squint_L": 0.7, "fx_squint_R": 0.7, "fx_brow_down_L": 0.6, "fx_brow_down_R": 0.6})
    cam = [float(v) for v in os.environ.get("CAM", "9.6,3.9,-8.2,7.2,3.75,-9.7,26").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], roll_deg=-4)

def shot_p6s():
    """MD17: insert, Jules's right hand loses the fabric: fingers open, sliding off"""
    r = shot_p6(); j = r["jules"]
    for f_ in ("index", "middle", "ring", "pinky"):
        for k_ in ("01", "02", "03"):
            pb = j.pose.bones[f"{f_}_{k_}_r"]; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0)
    ch.rot_bone(j, "hand_r", "x", -25)
    bpy.context.view_layer.update()
    cp, n, lf = _couch_axes(); hp = hand_pos(j, "r")
    camp = hp + n * 0.35 - lf * 0.8 + Vector((0, 0, 0.25))
    look_cam(camp, hp, 40, fstop=3.2)
    add_area("SlipKey", (camp.x, camp.z + 0.8, -camp.y), (hp.x, hp.z, -hp.y), 35, 0.8, C("#FFD2A0"))

def shot_p6r():
    """MD18: Mara resets her grip, straightens a little, dry head tilt: 'Gravity's a tenured professor.'"""
    r = shot_p6(); m = r["mara"]
    ch.rot_bone(m, "spine_03", "x", -8); ch.rot_bone(m, "spine_02", "z", -14); ch.rot_bone(m, "head", "y", -10); cheek_look(m, -62, -8)
    ch.face(m, {"exp_shock": 0.0, "fx_jaw_open": 0.0, "fx_brow_up_L": 0.7, "fx_brow_up_R": 0.0, "fx_squint_L": 0.0, "exp_deadpan": 0.6, "fx_smile_R": 0.3})
    cam = [float(v) for v in os.environ.get("CAM", "7.05,3.85,-7.35,6.75,4.35,-9.0,38").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_p6d():
    """MD20: after the thunk: breath out, Jules's head hangs, Mara upright; the couch jammed above them"""
    build_set(with_bus=False, with_street_couch=False)
    light_late_golden()
    cp = couch("couch_jam", (7.2, 4.0, -10.15), (18, 0, 7)); bpy.context.view_layer.update()
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j); ch.place(j, (7.62, 2.86, -8.6), 176)
    ch.rot_bone(j, "spine_02", "x", 22); cheek_look(j, 0, 30)
    bpy.context.view_layer.update(); R = j.matrix_world.to_3x3(); pel = j.matrix_world @ j.pose.bones["pelvis"].head
    for side, sx in (("l", 1), ("r", -1)):
        ch.ik(j, "lowerarm_" + side, pel + R @ Vector((0.16 * sx, -0.26, -0.3)), pel + R @ Vector((0.6 * sx, 0.2, 0.3)), name="knee" + side)
    ch.face(j, {"blink_L": 0.8, "blink_R": 0.8, "fx_jaw_open": 0.2, "fx_brow_inner_up": 0.5})
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (6.72, 3.04, -8.95), 150)
    cheek_look(m, 22, 4); ch.face(m, {"exp_deadpan": 0.5, "fx_smile_L": 0.35, "fx_brow_up_L": 0.5})
    cam = [float(v) for v in os.environ.get("CAM", "7.25,2.35,-5.9,7.15,3.6,-9.4,30").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_p7a():
    """MD22: the 3A door opens a sliver; two cans come out before the face"""
    build_set(with_bus=False, with_street_couch=False)
    light_evening()
    couch("couch_landing", (7.2, 3.62, -11.2), (4, 4, 13)); bpy.context.view_layer.update()
    bpy.data.objects["door3a"].hide_render = True
    quad("door3a_open", (7.2, 3.5 + 1.05, -13.9), 1.1, 2.1, mat("door_open", C("#FFC27A"), 1.0, emit=C("#FFB566"), emit_strength=3.0), "z+")
    box("door3a_ajar", (7.36, 3.5 + 1.05, -13.78), (0.78, 2.1, 0.06), M["door_gold"])
    t = ch.load_char("theo"); ch.set_action(t, "theo_idle", 30); ch.freeze(t); ch.place(t, (7.3, 3.5, -14.05), 0)
    ch.apply_finger_pose(t, "theo_grip_r", "r")
    ch.ik(t, "lowerarm_r", g(6.78, 4.75, -13.45), g(6.6, 4.2, -14.0), name="sneak")
    can_m = mat("can_cream", C("#F2E2B2"), 0.35, metal=0.2); can_b = mat("can_band", C("#FFCC40"), 0.35, emit=C("#FFCC40"), emit_strength=0.15)
    for k_, off in enumerate((Vector((0, 0, 0.05)), Vector((0.0, -0.09, 0.03)))):
        cn = ch.soda_can(f"can_{k_}", can_m, can_b); cn.location = hand_pos(t, "r", 0.6) + off
    add_area("DoorSpill", (6.7, 5.4, -13.2), (6.8, 4.6, -13.4), 30, 0.6, C("#FFC27A"))
    cam = [float(v) for v in os.environ.get("CAM", "7.6,4.95,-11.3,7.05,4.6,-13.8,40").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

# ---- last bus additions
def shot_lbm():
    """LB2: Mara alone at the shelter after close, weight on one hip, looking down the street"""
    build_set(with_bus=False, with_street_couch=False)
    light_lastbus(); timetable()
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (-12.4, 0.1, -2.45), -62)
    ch.rot_bone(m, "pelvis", "y", 6); cheek_look(m, 22, -2)
    ch.face(m, {"fx_brow_inner_up": 0.15, "fx_smile_L": 0.1})
    face_cam(m, 30, 2.2, lens=40, up=-0.35, fstop=4.0)

def shot_lbj():
    """LB3: Jules walking up the sidewalk, hands in his hoodie pocket, mostly silhouette against the street light"""
    build_set(with_bus=False, with_street_couch=False)
    light_lastbus(); timetable()
    j = ch.load_char("jules"); ch.set_action(j, "jules_walk", 22); ch.freeze(j); ch.place(j, (-16.4, 0.1, -0.9), 72)
    hands_in_pocket(j); cheek_look(j, 6, 4); ch.face(j, {"fx_press": 0.2})
    add_area("BackRim", (-19.5, 2.6, -0.2), (-16.4, 1.2, -0.9), 160, 1.0, C("#FFB46A"))
    cam = [float(v) for v in os.environ.get("CAM", "-13.55,0.85,0.5,-16.4,1.2,-0.9,38").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lb1():
    """LB4: 'Look at you. A night creature.' Mara's head turns with a small smile; Jules's hands stay in his pocket"""
    build_set(with_bus=False, with_street_couch=False)
    light_lastbus(); timetable()
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (-12.4, 0.1, -2.45), -62)
    ch.rot_bone(m, "spine_01", "y", -5); cheek_look(m, -26, 2)
    ch.face(m, {"exp_smirk": 0.6, "fx_brow_up_L": 0.55, "fx_squint_R": 0.2})
    j = ch.load_char("jules"); ch.set_action(j, "jules_walk", 22); ch.freeze(j); ch.place(j, (-15.0, 0.1, -1.0), 72)
    hands_in_pocket(j); cheek_look(j, 10, 0); ch.face(j, {"fx_smile": 0.3, "fx_brow_up_L": 0.3, "fx_brow_up_R": 0.3})
    cam = [float(v) for v in os.environ.get("CAM", "-18.2,1.5,2.4,-13.6,1.3,-1.8,35").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lbh():
    """LB5: both look off-panel right as headlight bloom catches their faces; slight lean, no blink"""
    build_set(with_bus=False, with_street_couch=False)
    light_lastbus(); timetable()
    add_area("Headbloom", (-4.0, 1.0, 0.9), (-12.2, 1.5, -0.1), 900, 0.8, C("#FFF0D0"))
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle", 30); ch.freeze(m); ch.place(m, (-12.7, 0.1, 0.1), 95)
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (-12.05, 0.1, -0.55), 80)
    hands_in_pocket(j)
    for rig in (m, j): ch.rot_bone(rig, "spine_02", "x", 5)
    cheek_look(m, 6, -3); cheek_look(j, 4, -2)
    ch.face(m, {"fx_eye_wide_L": 0.35, "fx_eye_wide_R": 0.35, "fx_brow_up_L": 0.3, "fx_brow_up_R": 0.3})
    ch.face(j, {"fx_eye_wide_L": 0.3, "fx_eye_wide_R": 0.3, "fx_squint_L": 0.2, "fx_squint_R": 0.2})
    cam = [float(v) for v in os.environ.get("CAM", "-10.1,1.55,1.0,-12.4,1.5,-0.25,40").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(2.4, 3.5))

def shot_lbbus():
    """LB6: the bus arrives, darker body, door folded open, cabin spill on the curb (GUS off: 'Harbor loop. Sit anywhere.')"""
    build_set(bus_at=-10.6, with_bus=True, with_street_couch=False)
    bpy.data.objects["bus_door"].hide_render = True
    light_lastbus(headlights=[((-6.0, 0.95, 1.8), (6.0, 0.0, 0.5)), ((-6.0, 0.95, 3.4), (6.0, 0.0, 3.0))])
    for k, z in enumerate((1.75, 3.45)):
        cyl(f"headlamp{k}", (-6.08, 0.95, z), 0.13, 0.06, mat("lamp_hot", C("#FFFFFF"), 0.3, emit=C("#FFF4DC"), emit_strength=30.0), "x", 16)
    box("bus_inside", (-13.0, 1.35, 2.6), (1.0, 1.8, 2.2), mat("bus_in", C("#FFE6C2"), 0.8, emit=C("#FFD9A6"), emit_strength=0.45))
    box("door_leaf", (-13.45, 1.15, 1.22), (0.12, 1.9, 0.05), M["dark"])
    add_area("DoorSpill", (-13.0, 2.0, 1.6), (-13.0, 0.0, 0.2), 30, 0.9, C("#FFD9A6"))
    timetable()
    quad("rider_counter", (-12.35, 1.38, 1.30), 0.16, 0.12, M["s_counter0"], "z-")
    cam = [float(v) for v in os.environ.get("CAM", "-14.7,1.1,-0.65,-12.7,1.3,1.33,28").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lbrail():
    """LB8: boarding insert: Jules's hand closes on the door rail, his weight going up the step"""
    m, j = lb_curb(0.0, jules=False)
    bpy.data.objects[m.name].hide_render = True
    for ch_ in m.children: ch_.hide_render = True
    cyl("door_rail", (-12.56, 1.15, 1.26), 0.025, 1.6, mat("rail", C("#C9C2B8"), 0.3, metal=0.8), "y", 12)
    box("bus_step", (-13.0, 0.2, 1.42), (1.0, 0.25, 0.3), M["dark"])
    j = ch.load_char("jules"); ch.set_action(j, "jules_walk", 8); ch.freeze(j); ch.place(j, (-12.95, 0.1, 0.78), 4)
    ch.rot_bone(j, "spine_02", "x", 8)
    ch.apply_finger_pose(j, "jules_grip_l", "l")
    ch.ik(j, "lowerarm_l", g(-12.6, 1.3, 1.22), g(-12.2, 0.9, 0.7), name="rail")
    hp = g(-12.56, 1.33, 1.26)
    look_cam(g(-11.95, 1.55, 0.45), hp, 42, fstop=3.2)

def lb_interior(bus_light=16):
    build_set(with_bus=False, with_street_couch=False)
    light_night(); night_bus()
    bus_open("busO", (-2.0, 0.0, 2.6), skip_near=(0.0, 2.0))
    add_area("BusCabin", (-2.0, 2.35, 2.6), (-2.0, 0.6, 2.6), bus_light, 3.0, C("#FFE2BC"), "RECTANGLE")

def shot_lbaisle():
    """LB9: they walk in down the empty aisle; Mara a step ahead. 'Every night. Me, the dish guy, two nurses...'"""
    lb_interior(20)
    m = ch.load_char("mara"); ch.set_action(m, "mara_walk", 10); ch.freeze(m); ch.place(m, (0.2, 0.66, 2.5), -90)
    cheek_look(m, -20, 0); ch.face(m, {"fx_smile_L": 0.3})
    j = ch.load_char("jules"); ch.set_action(j, "jules_walk", 26); ch.freeze(j); ch.place(j, (1.2, 0.66, 2.72), -90)
    hands_in_pocket(j); cheek_look(j, 12, 6)
    cam = [float(v) for v in os.environ.get("CAM", "-3.9,1.85,2.6,0.6,1.55,2.6,30").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lbjq():
    """LB11: Jules glances at the box: small head tilt, a squint. 'So it counts zero.'"""
    m, j = lb_curb(0.0)
    cheek_look(j, -12, 4); ch.rot_bone(j, "head", "y", 7)
    ch.face(j, {"fx_squint_L": 0.5, "fx_squint_R": 0.35, "fx_brow_down_L": 0.3, "fx_press": 0.2})
    face_cam(j, -30, 0.95, lens=60, up=-0.03, fstop=2.8)

def shot_lb3b():
    """LB12: Mara and the box: one-sided smile, she flicks the counter with a knuckle. 'It counts zero with confidence. Like the dean.'"""
    m, j = lb_curb(130.0, jules=False); m.location = g(-12.6, 0.1, 0.92)
    bpy.context.view_layer.update()
    ch.apply_finger_pose(m, "mara_grip_r", "r")
    tip = g(-12.35, 1.37, 1.24); sh = m.matrix_world @ m.pose.bones["upperarm_r"].head; d_ = (tip - sh).normalized()
    ch.ik(m, "lowerarm_r", tip - d_ * 0.1, m.matrix_world @ Vector((-0.8, 0.3, 0.9)), name="flick")
    cheek_look(m, -8, 2)
    ch.face(m, {"fx_smile_L": 0.6, "fx_brow_up_L": 0.45, "exp_deadpan": 0.3})
    cam = [float(v) for v in os.environ.get("CAM", "-11.35,1.55,-0.35,-12.45,1.4,1.0,44").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], dof=(1.75, 3.5))

def shot_lbclip():
    """LB13: insert: the driver's clipboard on the dash; tally marks, a coffee ring; no face, no names"""
    lb_interior(10)
    box("dash", (2.2, 1.05, 2.0), (0.5, 0.12, 1.0), M["dark"])
    brd = box("clip_board", (2.15, 1.125, 1.95), (0.25, 0.012, 0.33), mat("hardboard", C("#8A5A34"), 0.7)); brd.rotation_euler[2] = math.radians(14)
    pg = quad("clip_page", (0, 0, 0), 0.22, 0.29, M["s_clipboard"], "z+"); pg.location = g(2.15, 1.133, 1.96); pg.rotation_euler = (math.radians(-90), 0, math.radians(14))
    box("clip_metal", (2.15, 1.145, 1.81), (0.08, 0.02, 0.03), mat("clipm", C("#D8D4CC"), 0.25, metal=0.9))
    cyl("coffee", (2.35, 1.17, 2.25), 0.045, 0.12, mat("cup", C("#F4EEE2"), 0.5), "y", 18)
    add_area("DashLamp", (1.9, 1.9, 2.1), (2.15, 1.13, 1.95), 12, 0.4, C("#FFD9A6"))
    look_cam(g(1.75, 1.6, 2.2), g(2.17, 1.13, 1.97), 45, fstop=3.5)

def shot_lbsit():
    """LB14: they've just sat; she looks at him, then away. 'So when the dean says empty... he means not counted.'"""
    lb_interior(16)
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (-1.25, 0.52, 1.95), 90)
    sit(m); ch.rot_bone(m, "spine_02", "x", -2); cheek_look(m, -30, 4)
    ch.face(m, {"fx_brow_inner_up": 0.35, "blink_L": 0.35, "blink_R": 0.35})
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 40); ch.freeze(j); ch.place(j, (-0.15, 0.45, 3.45), 90)
    sit(j); cheek_look(j, 20, 2); ch.face(j, {"fx_brow_up_L": 0.2})
    cam = [float(v) for v in os.environ.get("CAM", "2.0,2.05,2.6,-0.7,1.35,2.7,30").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lbwide():
    """LB15: wider, more empty bus; shoulders settle; town lights in the glass. '...You can just ride.'"""
    lb_interior(14)
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (-1.25, 0.52, 1.95), 90)
    sit(m); ch.rot_bone(m, "spine_02", "x", -5); cheek_look(m, 40, 0)
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (-0.15, 0.45, 3.45), 90)
    sit(j); cheek_look(j, 10, 0)
    cam = [float(v) for v in os.environ.get("CAM", "-6.1,2.2,3.1,0.6,1.3,2.4,24").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_lb4j():
    """LB17: closer on Jules: he almost speaks; a hesitant hand comes off his knee. 'Want me to stop talking?'"""
    m, j = lb4_scene("a")
    cheek_look(j, 22, 2); ch.face(j, {"fx_smile": 0.0, "fx_jaw_open": 0.12, "fx_brow_inner_up": 0.35})
    bpy.context.view_layer.update(); R = j.matrix_world.to_3x3(); pel = j.matrix_world @ j.pose.bones["pelvis"].head
    ch.ik(j, "lowerarm_l", pel + R @ Vector((0.12, -0.42, 0.28)), pel + R @ Vector((0.7, 0.2, 0.2)), name="hes")
    hb = j.matrix_world @ j.pose.bones["head"].head
    look_cam(g(0.75, 1.95, -0.55), hb + Vector((0, 0, -0.12)), 62, fstop=4.0)


def shot_p6rf():
    """MD18 portrait inset: Mara's dry look for 'Gravity's a tenured professor' (couch hidden like p6m, laid over p6r as a portrait)"""
    r = shot_p6(); _hide_couch("couch_jam"); m = r["mara"]
    ch.rot_bone(m, "spine_03", "x", -10); ch.rot_bone(m, "head", "x", -26); ch.rot_bone(m, "head", "y", -12)
    ch.face(m, {"exp_shock": 0.0, "fx_jaw_open": 0.0, "fx_squint_L": 0.0, "exp_deadpan": 0.75, "fx_brow_up_L": 0.8, "fx_brow_up_R": 0.0, "fx_smile_R": 0.3, "blink_L": 0.25, "blink_R": 0.25})
    face_cam(m, 30, 0.85, up=-0.12)


# ================================================================ round 4: sit action, branches, micro-loop variants
def _couch_yaw(cp):
    n = cp.matrix_world.to_3x3() @ Vector((0.0, -1.0, 0.0)); return math.degrees(math.atan2(n.x, -n.y))

def seat_w(cp, x, z=0.12): return cw(cp, x, 0.56, z)

def seat_rig(name, cp, x, action_name, frame=24, z=0.12, anim="idle_relaxed", yaw_off=0.0):
    r = ch.load_char(name); ch.set_action(r, f"{name}_{anim}", 40); ch.freeze(r)
    ch.sit_on(r, action_name, seat_w(cp, x, z), _couch_yaw(cp) + yaw_off, frame)
    ch.freeze(r) if r.animation_data and r.animation_data.action else None
    return r

def landing_scene(light="evening"):
    build_set(with_bus=False, with_street_couch=False)
    (light_evening if light == "evening" else light_late_golden)()
    cp = couch("couch_landing", (7.2, 3.62, -11.2), (4, 4, 13)); bpy.context.view_layer.update()
    return cp

def shot_p6sit():
    """MD21: 'Honestly? Great couch.' Mara has just flopped onto the left end: the keyframed sit_flop 'land' frame, arms out"""
    cp = landing_scene()
    m = seat_rig("mara", cp, -0.62, "mara_sit_flop", frame=int(os.environ.get("SITF", 12)))
    cheek_look(m, 14, -4); ch.face(m, {"fx_smile": 0.7, "blink_L": 0.4, "blink_R": 0.4, "fx_brow_up_L": 0.35})
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle_relaxed", 40); ch.freeze(j); ch.place(j, (7.95, 3.5, -10.35), 215)
    cheek_look(j, -14, 4); ch.face(j, {"fx_brow_up_L": 0.45, "fx_smile_R": 0.25})
    cam = [float(v) for v in os.environ.get("CAM", "7.5,4.7,-7.7,7.0,4.1,-11.2,34").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def dust(cp, x):
    dm = mat("dust", C("#F3E6C8"), 1.0, emit=C("#F3E6C8"), emit_strength=0.25)
    for k, (dx, dy, dz, r) in enumerate(((0.0, 0.1, 0.1, 0.07), (0.12, 0.2, 0.0, 0.05), (-0.1, 0.26, 0.15, 0.06), (0.05, 0.36, 0.05, 0.04), (-0.2, 0.14, -0.1, 0.045))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r, location=(0, 0, 0)); o = bpy.context.active_object
        o.location = cw(cp, x + dx, 0.62 + dy, 0.2 + dz); o.data.materials.append(dm); bpy.ops.object.shade_smooth(); o.pass_index = 0

def sit_scene(jules_frame=16, mara_here=True, theo_here=True, key="evening"):
    cp = landing_scene(key)
    out = {"cp": cp}
    if mara_here:
        m = seat_rig("mara", cp, -0.62, "mara_sit_flop", 24); cheek_look(m, 12, 0); out["m"] = m
    j = seat_rig("jules", cp, 0.62, "jules_sit_flop", jules_frame, anim="idle"); out["j"] = j
    if theo_here:
        t = ch.load_char("theo"); ch.set_action(t, "theo_idle_relaxed", 40); ch.freeze(t)
        ch.sit_on(t, "theo_sit_flop", g(6.95, 3.5, -10.05), 25, 24, lift=0.14)
        ch.freeze(t) if t.animation_data and t.animation_data.action else None
        out["t"] = t
    return out

def shot_sit_j():
    """S1: Jules sits on the free end; the couch exhales dust. 'Okay. Five minutes.'  Mara on the other end, watching"""
    o = sit_scene(16, theo_here=False); cp = o["cp"]; j, m = o["j"], o["m"]
    cheek_look(j, -10, 6); ch.face(j, {"fx_press": 0.35, "fx_brow_up_L": 0.3, "fx_brow_up_R": 0.15, "blink_L": 0.3, "blink_R": 0.3})
    cheek_look(m, 40, 2); ch.face(m, {"exp_smirk": 0.75, "fx_brow_up_R": 0.6, "fx_squint_L": 0.2})
    dust(cp, 0.62)
    cam = [float(v) for v in os.environ.get("CAM", "7.5,4.7,-7.7,7.0,4.1,-11.2,34").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_sit_t():
    """S3: the landing wide: both seated, Theo on the top stair with his own can like a throne"""
    o = sit_scene(24, theo_here=True); j, m, t = o["j"], o["m"], o["t"]
    cheek_look(j, -8, 2); ch.face(j, {"fx_smile": 0.2})
    cheek_look(m, 30, 0); ch.face(m, {"fx_smile": 0.35})
    cheek_look(t, 10, 2); ch.face(t, {"fx_smile": 0.9, "fx_brow_up_L": 0.5, "fx_brow_up_R": 0.5})
    can_m = mat("can_cream", C("#F2E2B2"), 0.35, metal=0.2); can_b = mat("can_band", C("#FFCC40"), 0.35, emit=C("#FFCC40"), emit_strength=0.15)
    cn = ch.soda_can("can_t", can_m, can_b); cn.location = hand_pos(t, "r", 0.6) + Vector((0, 0, 0.0))
    cam = [float(v) for v in os.environ.get("CAM", "7.7,5.1,-7.1,7.0,4.0,-11.0,30").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_sit_q():
    """S7: after Mara leaves: Jules and Theo, the landing window light low; nobody is timing anybody"""
    o = sit_scene(24, mara_here=False, theo_here=True); j, t = o["j"], o["t"]
    cheek_look(j, -12, -4); ch.face(j, {"fx_smile": 0.18, "blink_L": 0.2, "blink_R": 0.2})
    cheek_look(t, 24, 0); ch.face(t, {"fx_smile": 0.35})
    add_area("WinSpill", (9.0, 5.0, -12.5), (7.2, 3.9, -11.2), 30, 1.0, C("#FFB46A"))
    cam = [float(v) for v in os.environ.get("CAM", "7.7,5.0,-7.3,7.0,4.0,-11.0,32").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

def shot_wr_tilt():
    """W4: wrestle: the couch on a hard tilt; Mara points at 'the good tilt', Jules strains: 'Why does it have a corner on every side?'"""
    build_set(with_bus=False, with_street_couch=False); light_late_golden()
    cp = couch("couch_wr", (7.2, 3.9, -10.9), (22, 8, 18)); bpy.context.view_layer.update()
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j); ch.place(j, (8.15, 3.5, -10.0), 200)
    for b_, d in (("spine_01", 12), ("spine_02", 12)): ch.rot_bone(j, b_, "x", d)
    cheek_look(j, -20, 6); ch.apply_finger_pose(j, "jules_grip_l", "l"); ch.apply_finger_pose(j, "jules_grip_r", "r")
    ch.ik(j, "lowerarm_l", cw(cp, 0.95, 0.15, 0.5), j.matrix_world @ Vector((0.9, -0.9, 1.0)), name="jl")
    ch.ik(j, "lowerarm_r", cw(cp, 1.15, 0.3, 0.2), j.matrix_world @ Vector((-0.9, -0.9, 1.0)), name="jr")
    ch.face(j, {"fx_squint_L": 0.45, "fx_brow_inner_up": 0.6, "fx_jaw_open": 0.15, "exp_worried": 0.5})
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle", 30); ch.freeze(m); ch.place(m, (6.25, 3.5, -9.6), 170)
    cheek_look(m, 20, 0); ch.apply_finger_pose(m, "mara_grip_l", "l"); ch.apply_finger_pose(m, "mara_grip_r", "r")
    bpy.context.view_layer.update(); R = m.matrix_world.to_3x3(); sp = m.matrix_world @ m.pose.bones["spine_03"].head
    ch.ik(m, "lowerarm_l", cw(cp, -0.95, 0.15, 0.5), m.matrix_world @ Vector((0.9, -0.9, 1.0)), name="ml")
    ch.ik(m, "lowerarm_r", sp + R @ Vector((-0.3, -0.45, 0.28)), sp + R @ Vector((-0.8, 0.1, -0.3)), name="mpt"); point_index(m, "r")
    ch.face(m, {"exp_smirk": 0.5, "fx_brow_up_L": 0.7, "fx_jaw_open": 0.4, "fx_smile_R": 0.4})
    cam = [float(v) for v in os.environ.get("CAM", "8.6,4.9,-7.6,7.1,4.3,-11.0,32").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6], roll_deg=-5)

def shot_wr_pat():
    """W6: Jules pats the couch's armrest, pleading: 'You're a very good couch. Please go upstairs.'"""
    build_set(with_bus=False, with_street_couch=False); light_late_golden()
    cp = couch("couch_wr", (7.2, 3.62, -10.9), (6, 6, 10)); bpy.context.view_layer.update()
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j); ch.place(j, (8.3, 3.5, -10.2), 140)
    ch.rot_bone(j, "spine_02", "x", 10); cheek_look(j, 0, 8)
    ch.apply_finger_pose(j, "jules_grip_r", "r")
    ch.ik(j, "lowerarm_r", cw(cp, 1.12, 0.95, 0.1), j.matrix_world @ Vector((-0.5, -0.6, 1.0)), name="pat")
    ch.apply_finger_pose(j, "jules_grip_l", "l"); ch.reach(j, "l", Vector((0.5, 0.0, -1.0)), 0.9, 0.2)
    ch.face(j, {"fx_brow_inner_up": 0.75, "fx_smile_L": 0.3, "fx_press": 0.1, "blink_L": 0.1})
    face_cam(j, -35, 1.7, lens=45, up=0.0, fstop=3.2)

def shot_wr_win():
    """W7: 'It's IN.' the couch squeezed through the 3A door; Mara fist up, Jules bent over his knees, Theo's can raised at the side"""
    build_set(with_bus=False, with_street_couch=False); light_evening()
    bpy.data.objects["door3a"].hide_render = True
    quad("door3a_open", (7.2, 3.5 + 1.05, -13.92), 1.1, 2.1, mat("door_open", C("#FFC27A"), 1.0, emit=C("#FFB566"), emit_strength=3.0), "z+")
    cp = couch("couch_in", (7.2, 3.52, -13.55), (0, 90, 0)); bpy.context.view_layer.update()
    m = ch.load_char("mara"); ch.set_action(m, "mara_idle_relaxed", 40); ch.freeze(m); ch.place(m, (6.5, 3.5, -12.2), 160)
    ch.apply_finger_pose(m, "mara_grip_l", "l"); ch.apply_finger_pose(m, "mara_grip_r", "r")
    ch.reach(m, "r", Vector((0.1, 0.5, 1.0)), 0.97, -0.1); ch.rot_bone(m, "spine_03", "x", -6)
    bpy.context.view_layer.update(); R = m.matrix_world.to_3x3(); pel = m.matrix_world @ m.pose.bones["pelvis"].head
    ch.ik(m, "lowerarm_l", pel + R @ Vector((0.2, -0.04, 0.06)), pel + R @ Vector((0.75, 0.3, 0.25)), name="mh")
    cheek_look(m, -14, -6); ch.face(m, {"fx_smile": 0.9, "fx_jaw_open": 0.5, "fx_brow_up_L": 0.6, "fx_brow_up_R": 0.6})
    j = ch.load_char("jules"); ch.set_action(j, "jules_idle", 30); ch.freeze(j); ch.place(j, (7.7, 3.5, -12.0), 190)
    ch.rot_bone(j, "spine_01", "x", 26); ch.rot_bone(j, "spine_02", "x", 24); cheek_look(j, -4, 24)
    bpy.context.view_layer.update(); R = j.matrix_world.to_3x3(); pelj = j.matrix_world @ j.pose.bones["pelvis"].head
    for side, sx in (("l", 1), ("r", -1)):
        ch.ik(j, "lowerarm_" + side, pelj + R @ Vector((0.16 * sx, -0.3, -0.34)), pelj + R @ Vector((0.6 * sx, 0.2, 0.3)), name="kn" + side)
    ch.face(j, {"blink_L": 0.7, "blink_R": 0.7, "fx_smile": 0.5, "fx_jaw_open": 0.25})
    t = ch.load_char("theo"); ch.set_action(t, "theo_idle", 30); ch.freeze(t); ch.place(t, (8.15, 3.5, -12.7), -150)
    ch.apply_finger_pose(t, "theo_grip_r", "r"); ch.reach(t, "r", Vector((-0.2, 0.3, 1.0)), 0.9, 0.2)
    can_m = mat("can_cream", C("#F2E2B2"), 0.35, metal=0.2); can_b = mat("can_band", C("#FFCC40"), 0.35, emit=C("#FFCC40"), emit_strength=0.15)
    cn = ch.soda_can("can_w", can_m, can_b); cn.location = hand_pos(t, "r", 0.6)
    ch.face(t, {"fx_smile": 0.9, "fx_brow_up_L": 0.6, "fx_brow_up_R": 0.6}); cheek_look(t, 0, -4)
    add_area("WinFront", (8.6, 5.2, -9.6), (7.2, 4.0, -12.4), 90, 2.0, C("#FFD8B0"))
    cam = [float(v) for v in os.environ.get("CAM", "7.35,4.7,-9.6,7.2,4.2,-13.0,30").split(",")]
    camera((cam[0], cam[1], cam[2]), (cam[3], cam[4], cam[5]), lens=cam[6])

# micro-loop variants: same scene, one small pose change, same camera
def _loop_variant(base_fn, edit):
    base_fn(); edit()

def shot_p8_base():
    shot_p8()

def _p8_rigs():
    return {n: _rig(n) for n in ("mara", "jules", "theo")}

def shot_p8_blink():
    shot_p8(); r = _p8_rigs()
    ch.face(r["mara"], {"blink_L": 1.0, "blink_R": 1.0}); ch.face(r["theo"], {"blink_L": 1.0, "blink_R": 1.0})

def shot_p8_breath():
    shot_p8(); r = _p8_rigs()
    for n_ in ("mara", "theo", "jules"):
        ch.rot_bone(r[n_], "spine_03", "x", -3.0); ch.rot_bone(r[n_], "clavicle_l", "z", 2.5); ch.rot_bone(r[n_], "clavicle_r", "z", -2.5)

def _lb4_rigs():
    return _rig("mara"), _rig("jules")

def shot_lb4_blink():
    shot_lb4(); m, j = _lb4_rigs(); ch.face(m, {"blink_L": 1.0, "blink_R": 1.0})

def shot_lb4_breath():
    shot_lb4(); m, j = _lb4_rigs()
    for r_ in (m, j): ch.rot_bone(r_, "spine_03", "x", -3.0); ch.rot_bone(r_, "clavicle_l", "z", 2.5); ch.rot_bone(r_, "clavicle_r", "z", -2.5)

def shot_lb4b_open():
    shot_lb4b(); m, j = _lb4_rigs(); ch.face(m, {"blink_L": 0.0, "blink_R": 0.0, "fx_smile": 0.25}); cheek_look(m, -6, 0)

def shot_lb4b_half():
    shot_lb4b(); m, j = _lb4_rigs(); ch.face(m, {"blink_L": 0.55, "blink_R": 0.55})

def shot_p1b_strap():
    shot_p1b(); j = _rig("jules")
    for o in bpy.data.objects:
        if o.name.startswith("bag"): o.location.z += 0.035; o.rotation_euler[0] += math.radians(6)
    ch.rot_bone(j, "clavicle_r", "z", -4.0); ch.rot_bone(j, "head", "z", 4)


SH = {"bgnight": shot_bgnight, "bg": lambda: shot_bg(False), "p1": shot_p1, "p6": shot_p6, "p6face": shot_p6face, "p8": shot_p8, "p2": shot_p2, "p3a": shot_p3a, "p3b": shot_p3b, "p4": shot_p4, "p5": shot_p5, "p6b": shot_p6b, "p7": shot_p7, "lb_bg": shot_lb_bg, "lb1": shot_lb1, "lb2": shot_lb2, "lb3": shot_lb3, "lb4": shot_lb4, "p6m": shot_p6m, "p6j": shot_p6j, "lb4b": shot_lb4b, "dh": shot_dh, "p4r": shot_p4r, "p5b": shot_p5b, "p5c": shot_p5c, "p6a": shot_p6a, "p7b": shot_p7b, "lb2b": shot_lb2b, "lb3b": shot_lb3b, "lb1b": shot_lb1b, "p1b": shot_p1b, "p3h": shot_p3h, "p4h": shot_p4h, "p5a": shot_p5a, "p6h": shot_p6h, "p6s": shot_p6s, "p6r": shot_p6r, "p6d": shot_p6d, "p6sit": shot_p6sit, "p7a": shot_p7a, "lbm": shot_lbm, "lbj": shot_lbj, "lbh": shot_lbh, "lbbus": shot_lbbus, "lbrail": shot_lbrail, "lbaisle": shot_lbaisle, "lbjq": shot_lbjq, "lbclip": shot_lbclip, "lbsit": shot_lbsit, "lbwide": shot_lbwide, "lb4j": shot_lb4j, "p6rf": shot_p6rf, "sit_j": shot_sit_j, "sit_t": shot_sit_t, "sit_q": shot_sit_q, "wr_tilt": shot_wr_tilt, "wr_pat": shot_wr_pat, "wr_win": shot_wr_win, "p8b": shot_p8_base, "p8_blink": shot_p8_blink, "p8_breath": shot_p8_breath, "lb4_blink": shot_lb4_blink, "lb4_breath": shot_lb4_breath, "lb4b_open": shot_lb4b_open, "lb4b_half": shot_lb4b_half, "p1b_strap": shot_p1b_strap}
SH[SHOT]()
if os.environ.get("HIDE_RAIL"):
    for o_ in bpy.data.objects:
        if o_.name.startswith("rail"): o_.hide_render = True
sc = setup_render(WIDTH, HEIGHT, SAMPLES)
SUN = {'p6m': (128, 10), 'p6j': (128, 10), 'p2': (150, 15), 'p3a': (150, 15), 'p3b': (150, 15), 'p4': (150, 15), 'p5': (150, 15), 'p6b': (128, 10), 'p7': (150, -3), 'lb_bg': (205, -9), 'lb1': (205, -9), 'lb2': (205, -9), 'lb3': (205, -9), 'lb4': (205, -9), 'bgnight': (150, -9), 'bg': (150, 15), 'p1': (150, 15), 'p6': (128, 10), 'p8': (150, -3), 'p6face': (128, 10), 'lb4b': (205, -9), 'dh': (150, 15), 'p4r': (150, 15), 'p5b': (150, 15), 'p5c': (150, 15), 'p6a': (128, 10), 'p7b': (150, -3), 'lb2b': (205, -9), 'lb3b': (205, -9), 'lb1b': (205, -9)}.get(SHOT, (205, -9) if SHOT.startswith('lb') else (150, -3) if SHOT.startswith(('sit', 'wr_win', 'p8')) else (128, 10) if SHOT.startswith('wr') else (150, 15))
camera_meta(TAG, SUN[0], SUN[1])
if os.environ.get('META_ONLY'): sys.exit(0)
render_with_passes(TAG)
