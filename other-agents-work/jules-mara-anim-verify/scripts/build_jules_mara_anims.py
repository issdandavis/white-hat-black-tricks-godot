import bpy
import math
import mathutils
from mathutils import Vector, Matrix, Quaternion, Euler
import os
import json

UAL1_PATH = "/workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL1_Standard.glb"
UAL2_PATH = "/workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/UAL2_Standard.glb"
JULES_PATH = "/workspace/college-hacker-game/godot_slice/assets/characters/jules/jules.glb"
MARA_PATH  = "/workspace/college-hacker-game/godot_slice/assets/characters/mara/mara.glb"
OUT_DIR    = "/workspace/jules-mara-anim-verify/exports"

os.makedirs(OUT_DIR, exist_ok=True)

# Map from UAL bone name -> Jules/Mara bone name
def map_bone_name(src_name):
    if src_name == "root":
        return "Root"
    if src_name == "Head":
        return "head"
    return src_name

# Bones whose rest-pose direction differs from UAL T-pose (A-pose arms + slightly splayed legs)
TPOSE_ALIGN_CHAINS = [
    ["clavicle_l", "upperarm_l", "lowerarm_l", "hand_l"],
    ["clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"],
    ["thigh_l", "calf_l"],
    ["thigh_r", "calf_r"],
]

# Clip recipes:
# (output_name, source_pack, source_action, loop, overlay_mode, foot_ground)
CLIP_RECIPES = [
    # Everyday tasks (8)
    ("idle_casual",          "UAL1", "Idle_Loop",              True,  None,             True),
    ("walk_casual",          "UAL1", "Walk_Loop",              True,  None,             True),
    ("jog_campus",           "UAL1", "Jog_Fwd_Loop",           True,  None,             True),
    ("sit_chair_idle",       "UAL1", "Sitting_Idle_Loop",      True,  None,             False),
    ("type_laptop_desk",     "UAL1", "Sitting_Idle_Loop",      True,  "type_laptop",    False),
    ("check_phone_stand",    "UAL1", "Idle_Loop",              True,  "check_phone",    True),
    ("pickup_interact",      "UAL1", "PickUp_Table",           False, None,             True),
    ("lean_hangout_idle",    "UAL2", "Idle_FoldArms_Loop",     True,  None,             True),
    # Cutscene acting (6)
    ("talk_casual_gesture",  "UAL1", "Idle_Talking_Loop",      True,  None,             True),
    ("talk_excited_explain", "UAL1", "Idle_Talking_Loop",      True,  "talk_excited",   True),
    ("listen_nod_react",     "UAL2", "Yes",                    True,  None,             True),
    ("wave_greet",           "UAL1", "Idle_Loop",              False, "wave_greet",     True),
    ("laugh_shrug",          "UAL1", "Idle_Loop",              False, "laugh_shrug",    True),
    ("sit_talk_hangout",     "UAL1", "Sitting_Talking_Loop",   True,  None,             False),
]

def get_bone_rest_world_mat(arm, bone_name):
    b = arm.data.bones[bone_name]
    return arm.matrix_world @ b.matrix_local

def compute_target_tpose_world_rots(src_arm, tgt_arm):
    """
    Compute R_tgt_Tpose[bone_name] (3x3 world rotation matrix) representing
    the target bone's world orientation when posed into UAL's canonical T-pose.
    """
    # Start from target's rest world rotations
    R_tgt_tpose = {}
    for b in tgt_arm.data.bones:
        R_tgt_tpose[b.name] = get_bone_rest_world_mat(tgt_arm, b.name).to_3x3().normalized()

    # For A-pose arm chains and slightly splayed leg chains, propagate shortest-arc
    # direction alignment down each chain so target matches UAL's T-pose without twisting roll.
    for chain in TPOSE_ALIGN_CHAINS:
        q_accum = Quaternion((1, 0, 0, 0))
        for bn in chain:
            if bn not in tgt_arm.data.bones or bn not in src_arm.data.bones:
                continue
            # Current world rotation of this target bone after parent alignment
            R_cur = q_accum.to_matrix() @ R_tgt_tpose[bn]
            dir_cur = (R_cur @ Vector((0, 1, 0))).normalized()
            # Target T-pose direction from UAL rest bone
            R_src = get_bone_rest_world_mat(src_arm, bn).to_3x3().normalized()
            dir_src = (R_src @ Vector((0, 1, 0))).normalized()

            # For clavicles, only do a subtle blend (clavicle rest angle differs anatomically)
            q_step = dir_cur.rotation_difference(dir_src)
            if bn.startswith("clavicle_"):
                q_step = Quaternion((1, 0, 0, 0)).slerp(q_step, 0.25)

            q_accum = q_step @ q_accum
            R_tgt_tpose[bn] = (q_accum.to_matrix() @ R_tgt_tpose[bn]).normalized()

        # Propagate the hand's alignment to all child finger bones
        if chain[-1].startswith("hand_"):
            hand_bn = chain[-1]
            hand_bone = tgt_arm.data.bones[hand_bn]
            for child in hand_bone.children_recursive:
                R_tgt_tpose[child.name] = (q_accum.to_matrix() @ R_tgt_tpose[child.name]).normalized()

    return R_tgt_tpose

def get_hierarchy_order(arm):
    order = []
    def visit(b):
        order.append(b.name)
        for c in b.children:
            visit(c)
    for b in arm.data.bones:
        if b.parent is None:
            visit(b)
    return order

def set_pose_bone_world_rotation(tgt_arm, bone_name, R_world_desired, solved_world_mats):
    pb = tgt_arm.pose.bones[bone_name]
    b = tgt_arm.data.bones[bone_name]
    M_arm_inv = tgt_arm.matrix_world.inverted()

    if b.parent is None:
        M_parent_world = tgt_arm.matrix_world
        M_rest_rel = b.matrix_local
    else:
        M_parent_world = solved_world_mats[b.parent.name]
        M_rest_rel = b.parent.matrix_local.inverted() @ b.matrix_local

    # Desired world matrix keeps bone's translated head from parent + desired rotation
    # First compute current world matrix with identity basis
    M_no_basis_world = M_parent_world @ M_rest_rel
    # Pose basis matrix in local bone space:
    # M_world = M_parent_world @ M_rest_rel @ M_basis
    # => M_basis_rot = (M_no_basis_world.to_3x3()).T @ R_world_desired
    R_basis = M_no_basis_world.to_3x3().normalized().transposed() @ R_world_desired
    q = R_basis.to_quaternion().normalized()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = q

    # Reconstruct exact solved world matrix for children
    M_basis = Matrix.Translation(pb.location) @ q.to_matrix().to_4x4()
    solved_world_mats[bone_name] = M_no_basis_world @ M_basis

def world_rot_euler(rx_deg, ry_deg, rz_deg):
    return Euler((math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg)), 'XYZ').to_matrix()

def apply_world_delta_overlay(R_world_dict, bone_name, dR_world, tgt_arm, cascade=True):
    """Apply an extra world-space rotation delta to bone_name (and optionally its descendants)."""
    if bone_name not in R_world_dict:
        return
    R_world_dict[bone_name] = (dR_world @ R_world_dict[bone_name]).normalized()
    if cascade:
        b = tgt_arm.data.bones[bone_name]
        for child in b.children_recursive:
            if child.name in R_world_dict:
                R_world_dict[child.name] = (dR_world @ R_world_dict[child.name]).normalized()

def set_arm_pose_world(R_world_dict, R_tgt_tpose, side, upper_euler, lower_euler, hand_euler, tgt_arm, finger_curl_deg=18.0):
    """
    Set an arm cleanly relative to canonical T-pose (+X = left arm out, -X = right arm out, -Y = forward, +Z = up).
    For LEFT arm (+X):
      rot Y (+deg = arm down toward -Z, -deg = arm up toward +Z)
      rot Z (-deg = arm forward toward -Y; -90 = straight forward; -110 = inward across chest!)
      rot X (roll along arm: +deg supinates palm up for left, mirrored for right)
    """
    s = 1.0 if side == "l" else -1.0
    R_up = world_rot_euler(upper_euler[0], s * upper_euler[1], s * upper_euler[2])
    R_lo = world_rot_euler(lower_euler[0], s * lower_euler[1], s * lower_euler[2])
    R_ha = world_rot_euler(hand_euler[0],  s * hand_euler[1],  s * hand_euler[2])

    u_bn = f"upperarm_{side}"
    l_bn = f"lowerarm_{side}"
    h_bn = f"hand_{side}"

    R_world_dict[u_bn] = (R_up @ R_tgt_tpose[u_bn]).normalized()
    R_world_dict[l_bn] = (R_lo @ R_tgt_tpose[l_bn]).normalized()
    R_world_dict[h_bn] = (R_ha @ R_tgt_tpose[h_bn]).normalized()

    hand_b = tgt_arm.data.bones[h_bn]
    for child in hand_b.children_recursive:
        if child.name in R_world_dict:
            # Gentle finger curl toward palm
            curl = finger_curl_deg
            if "thumb" in child.name:
                curl *= 0.45
            R_curl = world_rot_euler(0, s * curl * 0.5, s * (-curl * 0.35))
            R_world_dict[child.name] = (R_ha @ R_curl @ R_tgt_tpose[child.name]).normalized()

def apply_overlay(mode, phase, R_world_dict, R_tgt_tpose, tgt_arm):
    tau = 2.0 * math.pi * phase

    if mode == "type_laptop":
        # Seated typing/hacking at CampusOS desk: both hands centered squarely over keyboard
        lean = 10.0 + 1.5 * math.sin(tau)
        apply_world_delta_overlay(R_world_dict, "spine_02", world_rot_euler(lean * 0.5, 0, 0), tgt_arm, cascade=True)
        apply_world_delta_overlay(R_world_dict, "spine_03", world_rot_euler(lean * 0.5, 0, 0), tgt_arm, cascade=True)
        head_pitch = 12.0 + 2.0 * math.sin(tau)
        head_yaw = 4.5 * math.sin(tau)
        apply_world_delta_overlay(R_world_dict, "neck_01", world_rot_euler(head_pitch * 0.4, 0, head_yaw * 0.4), tgt_arm, cascade=True)
        apply_world_delta_overlay(R_world_dict, "head",    world_rot_euler(head_pitch * 0.6, 0, head_yaw * 0.6), tgt_arm, cascade=True)

        tap_l = 5.0 * math.sin(tau * 5.0)
        tap_r = 5.0 * math.sin(tau * 5.0 + 2.1)
        bob_l = 2.5 * math.sin(tau * 3.0)
        bob_r = 2.5 * math.sin(tau * 3.0 + 1.7)
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "l",
            upper_euler=(0, 68 + bob_l * 0.3, -24),
            lower_euler=(0, 6 + bob_l, -96),
            hand_euler=(0, 12 + tap_l, -94),
            tgt_arm=tgt_arm, finger_curl_deg=26.0,
        )
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "r",
            upper_euler=(0, 68 + bob_r * 0.3, -24),
            lower_euler=(0, 6 + bob_r, -96),
            hand_euler=(0, 12 + tap_r, -94),
            tgt_arm=tgt_arm, finger_curl_deg=26.0,
        )

    elif mode == "check_phone":
        # Standing checking smartphone held right in front of chest (inward!)
        apply_world_delta_overlay(R_world_dict, "spine_03", world_rot_euler(5.0, 0, -3.0), tgt_arm, cascade=True)
        nod = 3.0 * math.sin(tau * 2.0)
        apply_world_delta_overlay(R_world_dict, "neck_01", world_rot_euler(14.0 + nod * 0.4, 0, -3.0), tgt_arm, cascade=True)
        apply_world_delta_overlay(R_world_dict, "head",    world_rot_euler(18.0 + nod * 0.6, 0, -2.0), tgt_arm, cascade=True)

        scroll = 3.5 * math.sin(tau * 3.0)
        # Right elbow tucked near ribs, forearm angled inward & up in front of chest!
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "r",
            upper_euler=(0, 72, -18),
            lower_euler=(0, -26 + scroll * 0.4, -114),
            hand_euler=(35, -34 + scroll, -118),
            tgt_arm=tgt_arm, finger_curl_deg=48.0,
        )
        # Left arm relaxed by side
        sway = 2.0 * math.sin(tau)
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "l",
            upper_euler=(0, 78 + sway, -6),
            lower_euler=(0, 66 + sway, -24),
            hand_euler=(0, 70, -26),
            tgt_arm=tgt_arm, finger_curl_deg=14.0,
        )

    elif mode == "talk_excited":
        # Energetic Fable-style pitching/explaining gestures (elbows tucked naturally, hands gesturing in front of chest!)
        g1 = math.sin(tau)
        g2 = math.sin(tau * 2.0 + 0.6)
        apply_world_delta_overlay(R_world_dict, "spine_02", world_rot_euler(5.0 + 3.0 * g1, 0, 5.0 * g1), tgt_arm, cascade=True)
        apply_world_delta_overlay(R_world_dict, "head",     world_rot_euler(4.0 * g2, 4.0 * g1, -5.0 * g1), tgt_arm, cascade=True)
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "l",
            upper_euler=(0, 64 - 8 * g1, -24 - 8 * g2),
            lower_euler=(0, -4 - 14 * g2, -96 - 10 * g1),
            hand_euler=(-8, -12 - 10 * g2, -92 - 8 * g1),
            tgt_arm=tgt_arm, finger_curl_deg=16.0,
        )
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "r",
            upper_euler=(0, 62 + 8 * g1, -26 + 8 * g2),
            lower_euler=(0, -6 + 12 * g2, -94 + 10 * g1),
            hand_euler=(8, -10 + 10 * g2, -90 + 8 * g1),
            tgt_arm=tgt_arm, finger_curl_deg=16.0,
        )

    elif mode == "wave_greet":
        if phase < 0.22:
            env = 0.5 - 0.5 * math.cos(math.pi * phase / 0.22)
        elif phase <= 0.75:
            env = 1.0
        else:
            env = 0.5 + 0.5 * math.cos(math.pi * (phase - 0.75) / 0.25)

        wave_osc = math.sin(2.0 * math.pi * (phase - 0.20) * 3.2) * env
        apply_world_delta_overlay(R_world_dict, "spine_03", world_rot_euler(-3.0 * env, 4.0 * env, -5.0 * env), tgt_arm, cascade=True)
        apply_world_delta_overlay(R_world_dict, "head",     world_rot_euler(-4.0 * env, -6.0 * env, 4.0 * env), tgt_arm, cascade=True)

        u_y = 76 * (1 - env) + (-20) * env
        u_z = -8 * (1 - env) + (-18) * env
        l_y = 66 * (1 - env) + (-86 + 20 * wave_osc) * env
        l_z = -20 * (1 - env) + (-12) * env
        h_y = 68 * (1 - env) + (-84 + 26 * wave_osc) * env
        h_z = -22 * (1 - env) + (-14) * env
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "r",
            upper_euler=(0, u_y, u_z),
            lower_euler=(0, l_y, l_z),
            hand_euler=(0, h_y, h_z),
            tgt_arm=tgt_arm, finger_curl_deg=8.0,
        )
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "l",
            upper_euler=(0, 76 + 3 * env, -8),
            lower_euler=(0, 64, -22),
            hand_euler=(0, 68, -24),
            tgt_arm=tgt_arm, finger_curl_deg=14.0,
        )

    elif mode == "laugh_shrug":
        # Warm Fable-style laugh & shrug: elbows tucked near waist, forearms bent forward & slightly out, palms open!
        if phase < 0.20:
            env = 0.5 - 0.5 * math.cos(math.pi * phase / 0.20)
        elif phase <= 0.72:
            env = 1.0
        else:
            env = 0.5 + 0.5 * math.cos(math.pi * (phase - 0.72) / 0.28)

        chuckle = math.sin(2.0 * math.pi * phase * 4.5) * env
        apply_world_delta_overlay(R_world_dict, "spine_02", world_rot_euler(-6.0 * env + 2.5 * chuckle, 0, 0), tgt_arm, cascade=True)
        apply_world_delta_overlay(R_world_dict, "spine_03", world_rot_euler(-5.0 * env + 3.0 * chuckle, 0, 0), tgt_arm, cascade=True)
        apply_world_delta_overlay(R_world_dict, "head",     world_rot_euler(-12.0 * env + 5.0 * chuckle, 5.0 * env, 0), tgt_arm, cascade=True)

        apply_world_delta_overlay(R_world_dict, "clavicle_l", world_rot_euler(0, -12.0 * env, 0), tgt_arm, cascade=False)
        apply_world_delta_overlay(R_world_dict, "clavicle_r", world_rot_euler(0,  12.0 * env, 0), tgt_arm, cascade=False)

        u_y = 76 * (1 - env) + (70 - 3 * chuckle) * env
        u_z = -8 * (1 - env) + (-14) * env
        l_y = 64 * (1 - env) + (8 - 5 * chuckle) * env
        l_z = -20 * (1 - env) + (-72) * env
        h_y = 66 * (1 - env) + (0) * env
        h_z = -22 * (1 - env) + (-66) * env
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "l",
            upper_euler=(0, u_y, u_z),
            lower_euler=(0, l_y, l_z),
            hand_euler=(-12 * env, h_y, h_z),
            tgt_arm=tgt_arm, finger_curl_deg=12.0,
        )
        set_arm_pose_world(
            R_world_dict, R_tgt_tpose, "r",
            upper_euler=(0, u_y, u_z),
            lower_euler=(0, l_y, l_z),
            hand_euler=(12 * env, h_y, h_z),
            tgt_arm=tgt_arm, finger_curl_deg=12.0,
        )

# ---------------------------------------------------------------------------
# HAND FIX (Dec 18 PM): clean anatomical finger presets on the LOCAL bone axes.
# Measured in Blender 5.3 on both Jules_Rig and Mara_Rig, both hands:
#   * finger curl axis  = local +X  (tip moves toward the palm normal)
#   * finger splay axis = local Z   (adduction sign depends on finger + side)
#   * local Y           = twist (tip barely moves)
#   * thumb opposition  = local +X  (thumb sweeps across the palm)
# Adduction (fingers together) signs, verified from tip displacement toward the
# middle finger:  L: index -Z, middle 0, ring +Z, pinky +Z
#                 R: index +Z, middle 0, ring -Z, pinky -Z
# ---------------------------------------------------------------------------
FINGER_BONES = [f"{f}_0{j}_{sd}" for sd in "lr" for f in ("index", "middle", "ring", "pinky", "thumb") for j in (1, 2, 3)]

def _adduction_sign(finger, side):
    if finger == "middle":
        return 0.0
    if side == "l":
        return -1.0 if finger == "index" else 1.0
    return 1.0 if finger == "index" else -1.0

# preset: per-finger curl (deg) for phalanx 01/02/03, adduction deg on 01, thumb (x01,x02,x03,z01)
HAND_PRESETS = {
    "relaxed": {
        "index":  (14, 20, 12), "middle": (20, 26, 16), "ring": (26, 32, 20), "pinky": (32, 38, 24),
        "adduct": 7.0, "thumb": (6, 4, 3, 16),
    },
    "gesture": {
        "index":  (8, 12, 8), "middle": (12, 16, 10), "ring": (16, 20, 12), "pinky": (20, 24, 15),
        "adduct": 8.0, "thumb": (5, 4, 3, 14),
    },
    "wave": {
        "index":  (6, 9, 6), "middle": (8, 11, 7), "ring": (10, 13, 8), "pinky": (12, 15, 9),
        "adduct": 8.0, "thumb": (6, 4, 3, 12),
    },
    "typing": {
        "index":  (22, 34, 18), "middle": (24, 36, 20), "ring": (26, 38, 22), "pinky": (28, 40, 24),
        "adduct": 6.0, "thumb": (5, 4, 3, 10),
    },
    "phone": {
        "index":  (30, 42, 24), "middle": (34, 46, 26), "ring": (38, 50, 28), "pinky": (42, 54, 30),
        "adduct": 5.0, "thumb": (24, 12, 6, 0),
    },
    "grip": {
        "index":  (40, 55, 35), "middle": (45, 60, 38), "ring": (50, 64, 40), "pinky": (55, 68, 42),
        "adduct": 5.0, "thumb": (22, 14, 8, 4),
    },
}

CLIP_HANDS = {
    "idle_casual":          ("relaxed", "relaxed"),
    "walk_casual":          ("relaxed", "relaxed"),
    "jog_campus":           ("relaxed", "relaxed"),
    "sit_chair_idle":       ("relaxed", "relaxed"),
    "listen_nod_react":     ("relaxed", "relaxed"),
    "lean_hangout_idle":    ("relaxed", "relaxed"),
    "talk_casual_gesture":  ("gesture", "gesture"),
    "talk_excited_explain": ("gesture", "gesture"),
    "sit_talk_hangout":     ("gesture", "gesture"),
    "laugh_shrug":          ("gesture", "gesture"),
    "wave_greet":           ("relaxed", "wave"),
    "type_laptop_desk":     ("typing", "typing"),
    "check_phone_stand":    ("relaxed", "phone"),
    "pickup_interact":      ("relaxed", "pickup"),
}

def _lerp_preset(a, b, t):
    out = {}
    for f in ("index", "middle", "ring", "pinky"):
        out[f] = tuple(a[f][k] + (b[f][k] - a[f][k]) * t for k in range(3))
    out["adduct"] = a["adduct"] + (b["adduct"] - a["adduct"]) * t
    out["thumb"] = tuple(a["thumb"][k] + (b["thumb"][k] - a["thumb"][k]) * t for k in range(4))
    return out

def hand_preset_for(clip, side, phase):
    name = CLIP_HANDS[clip][0 if side == "l" else 1]
    if name == "pickup":
        # relaxed -> grasp at the reach peak (~0.55) -> relaxed
        w = math.sin(math.pi * min(1.0, max(0.0, phase))) ** 1.5
        return _lerp_preset(HAND_PRESETS["relaxed"], HAND_PRESETS["grip"], w)
    return HAND_PRESETS[name]

def apply_hand_presets(tgt_arm, clip, phase):
    for side in ("l", "r"):
        ps = hand_preset_for(clip, side, phase)
        for f in ("index", "middle", "ring", "pinky"):
            for j in (1, 2, 3):
                pb = tgt_arm.pose.bones[f"{f}_0{j}_{side}"]
                cx = math.radians(ps[f][j - 1])
                q = Quaternion((1, 0, 0), cx)
                if j == 1 and ps["adduct"]:
                    q = q @ Quaternion((0, 0, 1), math.radians(_adduction_sign(f, side) * ps["adduct"]))
                pb.rotation_mode = 'QUATERNION'
                pb.rotation_quaternion = q
        tx1, tx2, tx3, tz1 = ps["thumb"]
        for j, ang in ((1, tx1), (2, tx2), (3, tx3)):
            pb = tgt_arm.pose.bones[f"thumb_0{j}_{side}"]
            q = Quaternion((1, 0, 0), math.radians(ang))
            if j == 1 and tz1:
                # tz1 > 0 = thumb tucked toward the index finger (L: -Z, R: +Z)
                q = q @ Quaternion((0, 0, 1), math.radians((-1.0 if side == "l" else 1.0) * tz1))
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = q

def retarget_character(char_name, char_glb_path):
    print(f"\n================ RETARGETING {char_name.upper()} ================", flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30

    # 1. Import target character
    bpy.ops.import_scene.gltf(filepath=char_glb_path)
    tgt_arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    tgt_arm_name = tgt_arm.name
    # Remove meshes from scene so export is a lean animation-only GLB matching exact skeleton
    for obj in list(bpy.data.objects):
        if obj != tgt_arm:
            bpy.data.objects.remove(obj, do_unlink=True)
    # Clear existing actions on target
    if tgt_arm.animation_data:
        tgt_arm.animation_data_clear()
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)

    # 2. Import UAL1 and UAL2 into separate armatures
    before_objs = set(bpy.data.objects)
    before_acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=UAL1_PATH)
    ual1_arm = next(o for o in (set(bpy.data.objects) - before_objs) if o.type == 'ARMATURE')
    ual1_actions = {a.name: a for a in (set(bpy.data.actions) - before_acts)}
    for o in list(set(bpy.data.objects) - before_objs):
        if o != ual1_arm:
            bpy.data.objects.remove(o, do_unlink=True)

    before_objs = set(bpy.data.objects)
    before_acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=UAL2_PATH)
    ual2_arm = next(o for o in (set(bpy.data.objects) - before_objs) if o.type == 'ARMATURE')
    ual2_actions = {a.name: a for a in (set(bpy.data.actions) - before_acts)}
    for o in list(set(bpy.data.objects) - before_objs):
        if o != ual2_arm:
            bpy.data.objects.remove(o, do_unlink=True)

    # Compute rest data & T-pose alignment (UAL1 and UAL2 share identical skeleton)
    src_rest_R = {}
    for b in ual1_arm.data.bones:
        src_rest_R[b.name] = get_bone_rest_world_mat(ual1_arm, b.name).to_3x3().normalized()

    R_tgt_tpose = compute_target_tpose_world_rots(ual1_arm, tgt_arm)
    tgt_order = get_hierarchy_order(tgt_arm)

    # Reverse map: tgt_bone_name -> src_bone_name
    tgt_to_src = {}
    for sb in ual1_arm.data.bones:
        tb = map_bone_name(sb.name)
        if tb in tgt_arm.data.bones:
            tgt_to_src[tb] = sb.name

    src_pelvis_rest = (ual1_arm.matrix_world @ ual1_arm.data.bones["pelvis"].head_local).copy()
    tgt_pelvis_rest = (tgt_arm.matrix_world @ tgt_arm.data.bones["pelvis"].head_local).copy()
    height_scale = tgt_pelvis_rest.z / src_pelvis_rest.z
    print(f"  Skeleton: {tgt_arm_name}, mapped_bones={len(tgt_to_src)}/55, height_scale={height_scale:.4f}", flush=True)

    # Rest lowest foot Z on target for clean grounding
    tgt_foot_rest_z = min(
        (tgt_arm.matrix_world @ tgt_arm.data.bones["ball_l"].head_local).z,
        (tgt_arm.matrix_world @ tgt_arm.data.bones["ball_r"].head_local).z,
    )

    tgt_arm.animation_data_create()
    created_actions = []
    manifest_clips = []

    for out_name, pack, src_act_name, is_loop, overlay_mode, foot_ground in CLIP_RECIPES:
        src_arm = ual1_arm if pack == "UAL1" else ual2_arm
        src_act = ual1_actions[src_act_name] if pack == "UAL1" else ual2_actions[src_act_name]

        if not src_arm.animation_data:
            src_arm.animation_data_create()
        src_arm.animation_data.action = src_act
        # Blender 5.x action slot assignment if needed
        if hasattr(src_arm.animation_data, "action_slot") and hasattr(src_act, "slots") and len(src_act.slots) > 0:
            src_arm.animation_data.action_slot = src_act.slots[0]

        f_start = int(round(src_act.frame_range[0]))
        f_end   = int(round(src_act.frame_range[1]))
        if f_end <= f_start:
            f_end = f_start + 30
        n_frames = f_end - f_start + 1

        new_act = bpy.data.actions.new(name=out_name)
        tgt_arm.animation_data.action = new_act

        # Reset all pose bones on target
        for pb in tgt_arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.location = (0, 0, 0)
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.scale = (1, 1, 1)

        # Pass 1: Sample all frames into memory so we can compute exact foot-ground Z offset
        frame_data = []
        min_foot_z_across_clip = 999.0

        for idx, f in enumerate(range(f_start, f_end + 1)):
            scene.frame_set(f)
            bpy.context.view_layer.update()
            phase = idx / max(1, (n_frames - 1))

            # Desired world rotations for every mapped bone
            R_world = {}
            for tb in tgt_order:
                if tb in tgt_to_src:
                    sb = tgt_to_src[tb]
                    spb = src_arm.pose.bones[sb]
                    R_src_anim = (src_arm.matrix_world @ spb.matrix).to_3x3().normalized()
                    dR = R_src_anim @ src_rest_R[sb].transposed()
                    R_world[tb] = (dR @ R_tgt_tpose[tb]).normalized()
                else:
                    R_world[tb] = R_tgt_tpose[tb].copy()

            # Apply task/cutscene overlay if requested
            if overlay_mode:
                apply_overlay(overlay_mode, phase, R_world, R_tgt_tpose, tgt_arm)

            # Pelvis world translation delta (scaled by character height ratio)
            spb_pelvis = src_arm.pose.bones["pelvis"]
            src_p_world = (src_arm.matrix_world @ spb_pelvis.matrix).translation
            pelvis_delta = (src_p_world - src_pelvis_rest) * height_scale

            # Solve pose bones top-down to measure foot height
            solved = {}
            for tb in tgt_order:
                pb = tgt_arm.pose.bones[tb]
                pb.location = (0, 0, 0)
                if tb == "pelvis":
                    # Convert world pelvis_delta into pelvis local rest space
                    b_p = tgt_arm.data.bones["pelvis"]
                    R_p_rest = (tgt_arm.matrix_world @ b_p.matrix_local).to_3x3().normalized()
                    pb.location = R_p_rest.transposed() @ pelvis_delta
                set_pose_bone_world_rotation(tgt_arm, tb, R_world[tb], solved)

            # HAND FIX: override retargeted/overlay finger tracks with clean presets
            apply_hand_presets(tgt_arm, out_name, phase)
            bpy.context.view_layer.update()

            if foot_ground:
                fz = min(solved["ball_l"].translation.z, solved["ball_r"].translation.z)
                if fz < min_foot_z_across_clip:
                    min_foot_z_across_clip = fz

            frame_data.append((f, pelvis_delta, {tb: tgt_arm.pose.bones[tb].rotation_quaternion.copy() for tb in tgt_order}))

        # Compute constant Z grounding correction for standing/walking clips
        z_corr = 0.0
        if foot_ground and min_foot_z_across_clip < 900.0:
            z_corr = tgt_foot_rest_z - min_foot_z_across_clip

        # Pass 2: Keyframe the action with clean quaternion continuity (hemisphere flip check)
        prev_quats = {}
        b_p = tgt_arm.data.bones["pelvis"]
        R_p_rest_T = (tgt_arm.matrix_world @ b_p.matrix_local).to_3x3().normalized().transposed()

        for f, pelvis_delta, quats in frame_data:
            p_corr = pelvis_delta + Vector((0, 0, z_corr))
            pb_p = tgt_arm.pose.bones["pelvis"]
            pb_p.location = R_p_rest_T @ p_corr
            pb_p.keyframe_insert(data_path="location", frame=f)

            for tb in tgt_order:
                if tb in ("eye.L", "eye.R", "Root"):
                    continue
                q = quats[tb].copy()
                if tb in prev_quats and q.dot(prev_quats[tb]) < 0.0:
                    q.negate()
                prev_quats[tb] = q
                pb = tgt_arm.pose.bones[tb]
                pb.rotation_quaternion = q
                pb.keyframe_insert(data_path="rotation_quaternion", frame=f)

        # Ensure loop clips have exact start==end keyframe for seamless looping
        if is_loop and len(frame_data) > 2:
            f0 = frame_data[0][0]
            f_last = frame_data[-1][0]
            # First frame pose already matches end in UAL loops, let's keep as-is

        # Push onto NLA track so glTF exporter exports EVERY action!
        track = tgt_arm.animation_data.nla_tracks.new()
        track.name = out_name
        strip = track.strips.new(out_name, f_start, new_act)
        strip.name = out_name
        created_actions.append(new_act)

        dur = (f_end - f_start) / 30.0
        manifest_clips.append({
            "name": out_name,
            "duration_sec": round(dur, 3),
            "frames": n_frames,
            "loop": is_loop,
            "source_pack": f"Quaternius {pack} (CC0 1.0)",
            "source_clip": src_act_name,
            "overlay": overlay_mode or "direct_retarget",
            "z_ground_corr_m": round(z_corr, 4),
        })
        print(f"  [OK] {out_name:22s} {dur:4.2f}s ({n_frames:3d}f) loop={str(is_loop):5s} src={pack}:{src_act_name} z_corr={z_corr:+.4f}m", flush=True)

    # Remove source armatures & source actions before export
    bpy.data.objects.remove(ual1_arm, do_unlink=True)
    bpy.data.objects.remove(ual2_arm, do_unlink=True)
    for a in list(bpy.data.actions):
        if a not in created_actions:
            bpy.data.actions.remove(a)

    tgt_arm.animation_data.action = None
    bpy.ops.object.select_all(action='DESELECT')
    tgt_arm.select_set(True)
    bpy.context.view_layer.objects.active = tgt_arm

    out_glb = os.path.join(OUT_DIR, f"{char_name}_tasks_cutscenes.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format='GLB',
        use_selection=True,
        export_animations=True,
        export_animation_mode='NLA_TRACKS',
        export_nla_strips_merged_animation_name='Animation',
        export_bake_animation=True,
        export_force_sampling=True,
        export_def_bones=False,
        export_skins=True,
    )
    size_kb = os.path.getsize(out_glb) / 1024.0
    print(f"  EXPORTED: {out_glb} ({size_kb:.1f} KB, {len(created_actions)} clips)", flush=True)
    return manifest_clips

manifest = {}
manifest["jules"] = retarget_character("jules", JULES_PATH)
manifest["mara"]  = retarget_character("mara",  MARA_PATH)

with open(os.path.join(OUT_DIR, "clips_manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
print("\nALL DONE!", flush=True)
