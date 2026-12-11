"""Dec 5: meter pose clips for Jules (Kind-Cold, Rule-keeper-Rebel) as ADDITIVE poses.
Keys ONLY spine_01..03, neck_01, head, clavicle_l/r. Every clip is rest + offset (2 frames, loopable), so in Godot
AnimationNodeAdd2 (amount 0..1 = meter step 0..3) adds exactly the offset over idle / walk / talk.
meter_neutral = all seven bones at rest (the reference: Add2 with it adds nothing; use it as the RESET / zero check).
Axes (armature space; Jules faces -Y, his left is +X): +X rot = bend forward / chin down, +Y rot = roll to his left,
+Z rot = yaw to his left; clavicle: left +Z / right -Z = shoulders back (open), left -Y = left shoulder up.
usage: blender -b jules_build_v3.blend --python s21_meter_poses.py   (saves the blend; back it up first)"""
import bpy, math
from mathutils import Matrix, Vector
rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_Rig")][0]; CH = rig.name[:-4].lower()
bones = rig.data.bones
order = sorted(bones, key=lambda b: len(b.parent_recursive))
rest = {b.name: b.matrix_local.copy() for b in bones}
KEYED = ("spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_l", "clavicle_r")
def fk(basis):
    pose = {}
    for b in order:
        rr = (rest[b.parent.name].inverted() @ rest[b.name]) if b.parent else rest[b.name]
        pose[b.name] = ((pose[b.parent.name] @ rr) if b.parent else rr) @ basis[b.name]
    return pose
def tilt(basis, n_, deg, axis):
    pose = fk(basis); b = bones[n_]
    base = pose[b.parent.name] @ (rest[b.parent.name].inverted() @ rest[n_])
    new = Matrix.Rotation(math.radians(deg), 3, Vector(axis)) @ pose[n_].to_3x3().normalized()
    m4 = (base.to_3x3().normalized().inverted() @ new).to_4x4(); basis[n_] = m4
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
# degrees at the +-3 extreme (CORE_LOOP_VISUAL_NOTES.md 1.1; bumped ~1.5x after the Godot read test, see README)
POSES = {
    "meter_neutral": [],
    "meter_kind":  [("clavicle_l", 12, Z), ("clavicle_r", -12, Z), ("spine_03", -4.5, X), ("head", 6, Y), ("head", 3, X)],
    "meter_cold":  [("clavicle_l", -9, Z), ("clavicle_r", 9, Z), ("spine_03", 3, X), ("head", -9, X)],
    "meter_rule":  [("spine_01", -6, X), ("spine_02", -2, X), ("head", -2, X)],
    "meter_rebel": [("spine_01", 7.5, X), ("spine_02", 4.5, X), ("clavicle_l", -6, Y), ("head", 9, Z), ("head", -3, X)],
}
def write(name, ops):
    full = CH + "_" + name
    old = bpy.data.actions.get(full)
    if rig.animation_data is None: rig.animation_data_create()
    if old:
        for t in list(rig.animation_data.nla_tracks):
            if t.name == old.name: rig.animation_data.nla_tracks.remove(t)
        bpy.data.actions.remove(old)
    basis = {b.name: Matrix.Identity(4) for b in bones}
    for n_, deg, ax in ops: tilt(basis, n_, deg, ax)
    act = bpy.data.actions.new(full); act.use_fake_user = True
    rig.animation_data.action = act
    for n_ in KEYED:
        pb = rig.pose.bones[n_]; pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = basis[n_].to_quaternion()
        for f in (1, 2): pb.keyframe_insert("rotation_quaternion", frame=f, group=n_)
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    tr = rig.animation_data.nla_tracks.new(); tr.name = act.name
    tr.strips.new(act.name, 1, act); tr.mute = True
    rig.animation_data.action = None
    print("POSE", name, {n_: [round(math.degrees(a), 2) for a in basis[n_].to_euler()] for n_ in KEYED if basis[n_] != Matrix.Identity(4)})
for k, v in POSES.items(): write(k, v)
bpy.ops.wm.save_mainfile()
print("SAVED", bpy.data.filepath)
