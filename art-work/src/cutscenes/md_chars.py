"""Moving-day test: import the real 3D Jules / Mara / Theo glb (55-bone rig, 38 face shapes), pose them, give them props."""
import bpy, math
from mathutils import Vector, Matrix, Euler
from md_common import *

CH = A + "/characters/3d/"

def load_char(name):
    """name: jules|mara|theo. Returns the armature object. Rig stays at the origin until place() is called."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{CH}{name}.glb")
    new = [o for o in bpy.data.objects if o not in before]
    rig = [o for o in new if o.type == "ARMATURE"][0]
    for o in new:
        if o.type == "MESH":
            o.pass_index = {"jules": 10, "mara": 11, "theo": 12}[name]
    return rig

def meshes(rig):
    return [o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig]

def set_action(rig, action_name, frame):
    sc = bpy.context.scene
    act = bpy.data.actions[action_name]
    if rig.animation_data is None: rig.animation_data_create()
    rig.animation_data.action = act
    # blender 5: slots
    try:
        if act.slots: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    sc.frame_set(frame)
    bpy.context.view_layer.update()

def freeze(rig):
    """Keep the evaluated pose, drop the animation so we can edit it."""
    mats = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis = mats[pb.name]
    bpy.context.view_layer.update()

def apply_finger_pose(rig, action_name, side, frame=2):
    """copy a grip clip's finger bones (side = 'l' or 'r') onto the frozen pose"""
    act = bpy.data.actions[action_name]
    tmp = {}
    import re
    for fc in act.fcurves if hasattr(act, "fcurves") else _fcurves(act):
        m = re.match(r'pose\.bones\["(.+?)"\]\.(rotation_quaternion|location|scale|rotation_euler)', fc.data_path)
        if not m: continue
        bn, prop = m.groups()
        if not (bn.endswith("_" + side) and bn.split("_")[0] in ("index", "middle", "ring", "pinky", "thumb")): continue
        tmp.setdefault((bn, prop), {})[fc.array_index] = fc.evaluate(frame)
    for (bn, prop), vals in tmp.items():
        pb = rig.pose.bones[bn]; cur = list(getattr(pb, prop))
        for i, v in vals.items(): cur[i] = v
        setattr(pb, prop, cur)
    bpy.context.view_layer.update()

def _fcurves(act):
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out

def rot_bone(rig, bname, axis, deg):
    """rotate a pose bone about a rig-local axis ('x','y','z' or a Vector), around its head. Children follow. Rig-local = Blender axes at rest:
    x = character's left/right, y = backwards (character faces -y), z = up."""
    pb = rig.pose.bones[bname]
    ax = Vector({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]) if isinstance(axis, str) else Vector(axis)
    R = Matrix.Rotation(math.radians(deg), 4, ax)
    h = pb.head.copy(); T = Matrix.Translation(h)
    pb.matrix = T @ R @ T.inverted() @ pb.matrix
    bpy.context.view_layer.update()

def place(rig, loc_g, yaw_deg=0.0, scale=1.0):
    rig.rotation_mode = "XYZ"          # glTF import leaves QUATERNION mode, which silently ignored every yaw before Dec 5 PM
    rig.location = g(loc_g); rig.rotation_euler = (0, 0, math.radians(yaw_deg)); rig.scale = (scale,) * 3
    bpy.context.view_layer.update()

def empty(name, loc_world):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location = loc_world; e.empty_display_size = 0.05
    return e

def ik(rig, bone, target_world, pole_world=None, chain=2, pole_angle=0.0, name=None):
    """IK on `bone` (lowerarm_x / calf_x) toward a world-space point (a Blender Vector, use g())"""
    pb = rig.pose.bones[bone]
    t = empty((name or bone) + "_ik", target_world)
    c = pb.constraints.new("IK"); c.target = t; c.chain_count = chain; c.use_tail = True
    if pole_world is not None:
        p = empty((name or bone) + "_pole", pole_world); c.pole_target = p; c.pole_angle = math.radians(pole_angle)
    bpy.context.view_layer.update()
    return c

def bone_world(rig, bname, tail=False):
    pb = rig.pose.bones[bname]
    return rig.matrix_world @ (pb.tail if tail else pb.head)

def face(rig, shapes):
    """shapes: {key_name: value}. Applied to every mesh of the rig that has that key."""
    for o in meshes(rig):
        sk = o.data.shape_keys
        if not sk: continue
        for k, v in shapes.items():
            if k in sk.key_blocks: sk.key_blocks[k].value = v

def attach(obj, rig, bone, offset=Matrix.Identity(4)):
    """parent obj to a bone and place it at bone-world @ offset (offset in the bone's own frame)"""
    pb = rig.pose.bones[bone]
    world = rig.matrix_world @ pb.matrix @ offset
    obj.parent = rig; obj.parent_type = "BONE"; obj.parent_bone = bone
    obj.matrix_world = world

def soda_can(name, m_body, m_band):
    """a plain cream-soda can (no logo): 0.115 m tall, 0.066 m across"""
    body = cyl(name, (0, 0, 0), 0.033, 0.115, m_body, "y", 24)
    band = cyl(name + "_band", (0, 0, 0), 0.0335, 0.035, m_band, "y", 24); band.parent = body
    top = cyl(name + "_top", (0, 0, 0), 0.029, 0.006, mat("canTop", C("#C9CCD6"), 0.3, metal=0.8), "y", 24); top.parent = body; top.location = Vector((0, 0, 0.058))
    for o in (body, band): o.pass_index = 30
    return body

def prop_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = [o for o in new if o.parent is None][0]
    return root, new

def reach(rig, side, direction_world, frac=0.93, elbow_drop=0.55, name=None):
    """IK the arm so the hand lands `frac` of the arm length away from the shoulder in `direction_world` (always reachable)."""
    up = rig.pose.bones["upperarm_" + side]; lo = rig.pose.bones["lowerarm_" + side]
    L = (up.length + lo.length) * rig.scale[0] * 1.0 + (rig.pose.bones["hand_" + side].length * rig.scale[0] * 0.5)
    sh = rig.matrix_world @ up.head
    d = Vector(direction_world).normalized()
    target = sh + d * L * frac
    sgn = 1.0 if side == "l" else -1.0
    pole = sh + d * L * 0.35 + Vector((0, 0, -elbow_drop))
    return ik(rig, "lowerarm_" + side, target, pole, name=name), target


# ---------------------------------------------------------------- round 4: a real sit action (keyframed) with a couch flop
SIT_FLOP_FRAMES = {1: "stand", 6: "crouch", 9: "air", 12: "land", 16: "bounce", 24: "settle"}
SIT_DROP = 0.36                      # metres the pelvis sinks from standing to seated (thighs ~72 deg, knees over the cushion edge)
_SIT_KEYED = ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r",
              "hand_l", "hand_r", "thigh_l", "thigh_r", "calf_l", "calf_r", "foot_l", "foot_r")

def _sit_ops(stage, side_arm=22.0):
    """(bone, axis, degrees) list + pelvis drop for a stage of the flop. Arms swing out on landing, settle with hands on the thighs."""
    th, spine, drop = {"stand": (0, 0, 0.0), "crouch": (34, 8, 0.16), "air": (62, 4, 0.30), "land": (74, -12, SIT_DROP + 0.03),
                       "bounce": (72, -7, SIT_DROP - 0.04), "settle": (72, -9, SIT_DROP)}[stage]
    ops = []
    if th:
        for s in ("l", "r"):
            ops += [("thigh_" + s, "x", -th), ("calf_" + s, "x", th * 0.98)]       # rig-local +x swings a down-pointing bone BACKWARD, so forward is negative
        ops += [("thigh_l", "z", 5 if stage == "settle" else 3), ("thigh_r", "z", -5 if stage == "settle" else -3)]
    ops += [("spine_01", "x", spine * 0.4), ("spine_02", "x", spine * 0.4), ("spine_03", "x", spine * 0.2)]
    if stage in ("land", "bounce"):
        for s, sx in (("l", 1), ("r", -1)): ops += [("upperarm_" + s, "z", -38 * sx * (1 if stage == "land" else 0.5)), ("upperarm_" + s, "x", -12), ("lowerarm_" + s, "x", -24)]
        ops += [("head", "x", 8 if stage == "land" else 3)]
    elif stage == "settle":
        for s, sx in (("l", 1), ("r", -1)): ops += [("upperarm_" + s, "x", -26), ("upperarm_" + s, "z", -8 * sx), ("lowerarm_" + s, "x", -52)]
        ops += [("head", "x", 3)]
    elif stage in ("crouch", "air"):
        for s, sx in (("l", 1), ("r", -1)): ops += [("upperarm_" + s, "x", -(28 if stage == "crouch" else 6)), ("upperarm_" + s, "z", -(10 if stage == "crouch" else 30) * sx), ("lowerarm_" + s, "x", -30)]
    return ops, drop

def build_sit_action(rig, name):
    """Make a real Blender Action `name` with keys at SIT_FLOP_FRAMES on the rig's own bones (FK only, no IK, so it exports to glTF).
    Returns the action; leaves the rig on the last frame ('settle'). Call after freeze() so the standing pose is the base."""
    base = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
    if rig.animation_data is None: rig.animation_data_create()
    rig.animation_data.action = None
    act = None
    for fr, stage in SIT_FLOP_FRAMES.items():
        for pb in rig.pose.bones: pb.matrix_basis = base[pb.name]
        bpy.context.view_layer.update()
        ops, drop = _sit_ops(stage)
        for b, ax, dg in ops: rot_bone(rig, b, ax, dg)
        pel = rig.pose.bones["pelvis"]; pel.matrix = Matrix.Translation(Vector((0, 0, -drop))) @ pel.matrix
        bpy.context.view_layer.update()
        for bn in _SIT_KEYED:
            pb = rig.pose.bones[bn]; pb.rotation_mode = "QUATERNION"
            pb.keyframe_insert("rotation_quaternion", frame=fr)
            if bn == "pelvis": pb.keyframe_insert("location", frame=fr)
    act = rig.animation_data.action; act.name = name
    bpy.context.scene.frame_set(SIT_FLOP_FRAMES and max(SIT_FLOP_FRAMES)); bpy.context.view_layer.update()
    return act

def sit_on(rig, name, seat_world, yaw_deg, frame=24, lift=0.17):
    """build the sit action on a frozen rig, show `frame`, and shift the rig so the pelvis sits `lift` above seat_world (a Blender-space Vector)"""
    place(rig, (0, 0, 0), yaw_deg)
    build_sit_action(rig, name)
    bpy.context.scene.frame_set(frame); bpy.context.view_layer.update()
    pel = rig.matrix_world @ rig.pose.bones["pelvis"].head
    tgt = seat_world + Vector((0, 0, lift))
    rig.location = rig.location + (tgt - pel); bpy.context.view_layer.update()
    return rig
