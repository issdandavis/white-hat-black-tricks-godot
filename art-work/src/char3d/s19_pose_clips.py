"""Keyframed pose clips (run from s19_anim_extra.py, which exec()s this in its namespace: rig, bones, rest, fk, _set_rot, CH, RWi).
grip_r / grip_l : fist on one hand (all fingers + thumb curled) over the relaxed idle. For the Zeus bolt and the knight sword (right)
                  and the shield strap (left). Meant as an overlay: blend it with a bone filter on the finger bones (AnimationTree
                  Blend2 / OneShot filters), or play it as a full-body hold.
zeus_raise      : (Jules) bolt arm thrown straight up, other hand on the hip, chest out, chin up: 0.3 s up, small overshoot, hold.
zeus_hold       : the held end pose, loopable.
CURL sign checked visually in the hand close-up render (see movement_animation/previews)."""
import bpy, math
from mathutils import Matrix, Vector
CURL = float(os.environ.get("CURL", "1"))
FING = ("index", "middle", "ring", "pinky")
def base_from(actname, f=1):
    act = bpy.data.actions[actname]
    ad = rig.animation_data; ad.action = act
    try:
        if act.slots and ad.action_slot is None: ad.action_slot = act.slots[0]
    except Exception: pass
    bpy.context.scene.frame_set(f)
    b = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
    ad.action = None
    for pb in rig.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    return b
def fist(basis, s, k=1.0):
    for fn in FING:
        for j, a in zip(("01", "02", "03"), (68, 95, 62)):
            n = "%s_%s_%s" % (fn, j, s)
            if n in basis: basis[n] = basis[n] @ Matrix.Rotation(math.radians(a * k * CURL), 4, "X")
    for j, a in zip(("01", "02", "03"), (18, 28, 38)):
        n = "thumb_%s_%s" % (j, s)
        if n in basis: basis[n] = basis[n] @ Matrix.Rotation(math.radians(a * k * CURL), 4, "X")
def aim(basis, b, child, target):
    pose = fk(basis)
    d = (pose[child].translation - pose[b].translation)
    R = d.rotation_difference((RWi.to_3x3() @ Vector(target)).normalized()).to_matrix()
    _set_rot(basis, pose, b, R @ pose[b].to_3x3().normalized())
def tilt(basis, b, deg, axis=(1, 0, 0)):
    pose = fk(basis)
    R = Matrix.Rotation(math.radians(deg), 3, Vector(axis))
    _set_rot(basis, pose, b, R @ pose[b].to_3x3().normalized())
def write_clip(name, frames):
    """frames: list of (frame_number, basis dict)"""
    old = bpy.data.actions.get(CH + "_" + name)
    if old:
        for t in list(rig.animation_data.nla_tracks):
            if t.name == old.name: rig.animation_data.nla_tracks.remove(t)
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(CH + "_" + name); act.use_fake_user = True
    rig.animation_data.action = act
    for pb in rig.pose.bones: pb.rotation_mode = "QUATERNION"
    for fno, basis in frames:
        for n_, m4 in basis.items():
            pb = rig.pose.bones[n_]; pb.rotation_quaternion = m4.to_quaternion()
            pb.keyframe_insert("rotation_quaternion", frame=fno, group=n_)
            if n_ in ("pelvis", "Root"):
                pb.location = m4.translation; pb.keyframe_insert("location", frame=fno, group=n_)
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    tr = rig.animation_data.nla_tracks.new(); tr.name = act.name
    tr.strips.new(act.name, 1, act); tr.mute = True
    rig.animation_data.action = None
    print("ANIM", name, "frames", frames[-1][0], "(keyframed)")
B0 = base_from(CH + "_idle_relaxed", 1)
for s in ("r", "l"):
    g = {k: v.copy() for k, v in B0.items()}; fist(g, s)
    write_clip("grip_" + s, [(1, g), (2, {k: v.copy() for k, v in g.items()})])
if CH == "jules" or os.environ.get("ZEUS_ALL"):
    up = {k: v.copy() for k, v in B0.items()}
    tilt(up, "spine_03", -7); tilt(up, "head", -8)
    aim(up, "upperarm_r", "lowerarm_r", (-0.30, 0.02, 0.95)); aim(up, "lowerarm_r", "hand_r", (-0.10, -0.08, 0.99))
    aim(up, "upperarm_l", "lowerarm_l", (0.62, 0.18, -0.76)); aim(up, "lowerarm_l", "hand_l", (-0.66, -0.12, -0.74))
    fist(up, "r")
    over = {k: v.copy() for k, v in up.items()}; tilt(over, "spine_03", -3); tilt(over, "upperarm_r", 4, (0, 1, 0))
    mid = {k: v.copy() for k, v in B0.items()}; fist(mid, "r", 0.6)
    tilt(mid, "spine_03", -3)
    aim(mid, "upperarm_r", "lowerarm_r", (-0.75, -0.25, 0.45)); aim(mid, "lowerarm_r", "hand_r", (-0.2, -0.35, 0.9))
    breathe = {k: v.copy() for k, v in up.items()}; tilt(breathe, "spine_03", -2)
    write_clip("zeus_raise", [(1, B0), (5, mid), (9, over), (13, up), (40, breathe), (60, up)])
    write_clip("zeus_hold", [(1, up), (30, breathe), (60, up)])
