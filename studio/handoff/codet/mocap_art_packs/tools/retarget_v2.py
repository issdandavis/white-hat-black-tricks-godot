"""retarget_v2: Graphy 2 fork of Codet's motion_packs/retarget.py with the shoulder fix (see FIX notes). Original: Retarget BVH skeletons (CMU MotionBuilder-friendly / humanoid BVH) to our 20-DOF Jolt body (MIT, original)."""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from motion_packs.body_dofs import DOF_INDEX, DOF_NAMES, NUM_DOFS, clamp_q
from motion_packs.bvh_parser import BVHData, _rot_z, euler_channels_to_matrices, matrix_to_euler_xzy

# CMU ASF/BVH unit -> meters: (1.0 / 0.45) * 2.54 / 100.0 (from mocap.cs.cmu.edu FAQs)
CMU_TO_METERS = (1.0 / 0.45) * 0.0254


@dataclass
class RetargetedClip:
    clip_id: str
    description: str
    source_file: str
    source_url: str
    fps: float
    duration_s: float
    q: np.ndarray         # (T, 20) radians, clamped to Jolt body_spec limits
    dq: np.ndarray        # (T, 20) rad/s
    root_pos: np.ndarray  # (T, 3) meters
    root_vel: np.ndarray  # (T, 3) m/s
    seed_states: dict[str, list[float]]
    features: dict[str, float]


def _find_joint(bvh: BVHData, candidates: list[str]) -> str | None:
    lower_map = {k.lower(): k for k in bvh.joint_index}
    for c in candidates:
        if c in bvh.joint_index:
            return c
        if c.lower() in lower_map:
            return lower_map[c.lower()]
    return None


def _joint_rel_matrices(bvh: BVHData, joint_name: str | None, ref_frame: int = 0) -> np.ndarray:
    """Return (T, 3, 3) rotation matrices for a joint relative to ref_frame (T-pose)."""
    t = bvh.num_frames
    if joint_name is None:
        return np.broadcast_to(np.eye(3, dtype=np.float64), (t, 3, 3)).copy()
    chs, vals = bvh.joint_channel_values(joint_name)
    mats = euler_channels_to_matrices(chs, vals)
    r0_t = mats[ref_frame].T
    return np.einsum("ij,tjk->tik", r0_t, mats)


def _extract_root_pos(bvh: BVHData, scale: float) -> np.ndarray:
    root = bvh.joints[0]
    chs, vals = bvh.joint_channel_values(root.name)
    pos = np.zeros((bvh.num_frames, 3), dtype=np.float64)
    for ci, ch in enumerate(chs):
        cl = ch.lower()
        if cl == "xposition":
            pos[:, 0] = vals[:, ci] * scale
        elif cl == "yposition":
            pos[:, 1] = vals[:, ci] * scale
        elif cl == "zposition":
            pos[:, 2] = vals[:, ci] * scale
    return pos


def _wrap(a: np.ndarray) -> np.ndarray:
    return (a + np.pi) % (2.0 * np.pi) - np.pi


def _best_xzy(r: np.ndarray, ix: int, iz: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """FIX (Graphy 2): XZY Euler has two solutions (x, z, y) and (x+pi, pi-z, y+pi). Pick, per frame, the one that
    violates the body_spec pitch/roll limits least, so overhead reaches land on -2.8 pitch instead of a wrapped +3.14."""
    from motion_packs.body_dofs import DOF_LOWER, DOF_UPPER
    x1, z1, y1 = matrix_to_euler_xzy(r)
    x2, z2, y2 = _wrap(x1 + np.pi), _wrap(np.pi - z1), _wrap(y1 + np.pi)

    def near_x(x: np.ndarray) -> np.ndarray:  # 2*pi-equivalent pitch closest to the legal range
        c = 0.5 * (DOF_LOWER[ix] + DOF_UPPER[ix])
        return c + _wrap(x - c)
    x1, x2 = near_x(x1), near_x(x2)
    def viol(x: np.ndarray, z: np.ndarray) -> np.ndarray:
        return (np.maximum(0, DOF_LOWER[ix] - x) + np.maximum(0, x - DOF_UPPER[ix])
                + np.maximum(0, DOF_LOWER[iz] - z) + np.maximum(0, z - DOF_UPPER[iz]))
    use2 = viol(x2, z2) + 1e-9 < viol(x1, z1)
    return np.where(use2, x2, x1), np.where(use2, z2, z1), np.where(use2, y2, y1)


def retarget_bvh_to_20dof(
    bvh: BVHData,
    clip_id: str,
    description: str = "",
    source_url: str = "",
    target_fps: float = 30.0,
    max_seconds: float = 8.0,
    drop_tpose_frame0: bool = True,
    position_scale: float = CMU_TO_METERS,
) -> RetargetedClip:
    """Retarget a humanoid BVH file into our exact 20-DOF Jolt embodied body joint space."""
    if bvh.num_frames < 3:
        raise ValueError(f"BVH {clip_id} has too few frames ({bvh.num_frames})")

    ref_idx = 0
    j_lower_back = _find_joint(bvh, ["LowerBack", "Spine", "lowerback"])
    j_spine = _find_joint(bvh, ["Spine", "Spine1", "upperback"])
    j_spine1 = _find_joint(bvh, ["Spine1", "Thorax", "thorax"])
    j_neck = _find_joint(bvh, ["Neck", "Neck1", "Head", "lowerneck"])
    j_head = _find_joint(bvh, ["Head", "head"])
    j_l_arm = _find_joint(bvh, ["LeftArm", "lhumerus", "LeftUpperArm"])
    j_r_arm = _find_joint(bvh, ["RightArm", "rhumerus", "RightUpperArm"])
    j_l_fore = _find_joint(bvh, ["LeftForeArm", "lradius", "LeftLowerArm"])
    j_r_fore = _find_joint(bvh, ["RightForeArm", "rradius", "RightLowerArm"])
    j_l_upleg = _find_joint(bvh, ["LeftUpLeg", "lfemur", "LeftThigh"])
    j_r_upleg = _find_joint(bvh, ["RightUpLeg", "rfemur", "RightThigh"])
    j_l_leg = _find_joint(bvh, ["LeftLeg", "ltibia", "LeftShin"])
    j_r_leg = _find_joint(bvh, ["RightLeg", "rtibia", "RightShin"])
    j_l_foot = _find_joint(bvh, ["LeftFoot", "lfoot"])
    j_r_foot = _find_joint(bvh, ["RightFoot", "rfoot"])

    # Relative rotation matrices (T, 3, 3) vs Frame 0 T-pose
    r_lb = _joint_rel_matrices(bvh, j_lower_back, ref_idx)
    r_sp = _joint_rel_matrices(bvh, j_spine, ref_idx)
    if j_spine1 and j_spine1 != j_spine:
        r_sp = r_sp @ _joint_rel_matrices(bvh, j_spine1, ref_idx)

    r_nk = _joint_rel_matrices(bvh, j_neck, ref_idx)
    if j_head and j_head != j_neck:
        r_nk = r_nk @ _joint_rel_matrices(bvh, j_head, ref_idx)

    # Arms: T-pose is horizontal (+X left, -X right); body_spec rest pose is arms straight down (-Y).
    # FIX (Graphy 2): the T-pose offset must be applied on the RIGHT (rest-frame) side: R_from_down = L_rel @ Rz(+-90deg).
    # Codet's original Rz @ L turned forward/back arm swings into sideways abduction (arm-forward -> pitch +1.57, roll +1.57).
    r_la = np.einsum("tij,jk->tik", _joint_rel_matrices(bvh, j_l_arm, ref_idx), _rot_z(np.array(np.pi / 2.0)))
    r_ra = np.einsum("tij,jk->tik", _joint_rel_matrices(bvh, j_r_arm, ref_idx), _rot_z(np.array(-np.pi / 2.0)))
    r_lf = _joint_rel_matrices(bvh, j_l_fore, ref_idx)
    r_rf = _joint_rel_matrices(bvh, j_r_fore, ref_idx)

    r_lul = _joint_rel_matrices(bvh, j_l_upleg, ref_idx)
    r_rul = _joint_rel_matrices(bvh, j_r_upleg, ref_idx)
    r_ll = _joint_rel_matrices(bvh, j_l_leg, ref_idx)
    r_rl = _joint_rel_matrices(bvh, j_r_leg, ref_idx)
    r_lfo = _joint_rel_matrices(bvh, j_l_foot, ref_idx)
    r_rfo = _joint_rel_matrices(bvh, j_r_foot, ref_idx)

    q_raw = np.zeros((bvh.num_frames, NUM_DOFS), dtype=np.float64)

    # Waist (LowerBack): forward bend +X, lateral roll Z, yaw Y
    wx, wz, wy = matrix_to_euler_xzy(r_lb)
    q_raw[:, DOF_INDEX["waist_pitch"]] = wx
    q_raw[:, DOF_INDEX["waist_roll"]] = wz
    q_raw[:, DOF_INDEX["waist_yaw"]] = wy

    # Upper spine (Spine + Spine1)
    spx, spz, _ = matrix_to_euler_xzy(r_sp)
    q_raw[:, DOF_INDEX["spine_pitch"]] = spx
    q_raw[:, DOF_INDEX["spine_roll"]] = spz

    # Neck + Head
    nkx, _, _ = matrix_to_euler_xzy(r_nk)
    q_raw[:, DOF_INDEX["neck_pitch"]] = nkx

    # Shoulders
    slx, slz, _ = _best_xzy(r_la, DOF_INDEX["shoulder_l_pitch"], DOF_INDEX["shoulder_l_roll"])
    srx, srz, _ = _best_xzy(r_ra, DOF_INDEX["shoulder_r_pitch"], DOF_INDEX["shoulder_r_roll"])
    q_raw[:, DOF_INDEX["shoulder_l_pitch"]] = slx
    q_raw[:, DOF_INDEX["shoulder_l_roll"]] = slz
    q_raw[:, DOF_INDEX["shoulder_r_pitch"]] = srx
    q_raw[:, DOF_INDEX["shoulder_r_roll"]] = srz

    # Elbows: body_spec elbow flexion is NEGATIVE X in [-2.5, 0.0]
    el_bend = np.arccos(np.clip((np.trace(r_lf, axis1=1, axis2=2) - 1.0) * 0.5, -1.0, 1.0))
    er_bend = np.arccos(np.clip((np.trace(r_rf, axis1=1, axis2=2) - 1.0) * 0.5, -1.0, 1.0))
    q_raw[:, DOF_INDEX["elbow_l"]] = -el_bend
    q_raw[:, DOF_INDEX["elbow_r"]] = -er_bend

    # Hips: flexion toward +Z is NEGATIVE X; left abduction +Z, right -Z
    hlx, hlz, _ = matrix_to_euler_xzy(r_lul)
    hrx, hrz, _ = matrix_to_euler_xzy(r_rul)
    q_raw[:, DOF_INDEX["hip_l_pitch"]] = hlx
    q_raw[:, DOF_INDEX["hip_l_roll"]] = hlz
    q_raw[:, DOF_INDEX["hip_r_pitch"]] = hrx
    q_raw[:, DOF_INDEX["hip_r_roll"]] = hrz

    # Knees: body_spec knee flexion is POSITIVE X in [0.0, 2.4]
    klx, _, _ = matrix_to_euler_xzy(r_ll)
    krx, _, _ = matrix_to_euler_xzy(r_rl)
    q_raw[:, DOF_INDEX["knee_l"]] = np.abs(klx)
    q_raw[:, DOF_INDEX["knee_r"]] = np.abs(krx)

    # Ankles: plantar-flexion (toes down) POSITIVE X in [-0.6, 0.9]
    alx, _, _ = matrix_to_euler_xzy(r_lfo)
    arx, _, _ = matrix_to_euler_xzy(r_rfo)
    q_raw[:, DOF_INDEX["ankle_l"]] = alx
    q_raw[:, DOF_INDEX["ankle_r"]] = arx

    root_pos = _extract_root_pos(bvh, scale=position_scale)

    # Drop synthetic T-pose frame 0 for CMU cgspeed BVHs
    start_f = 1 if (drop_tpose_frame0 and bvh.num_frames > 3) else 0
    q_raw = q_raw[start_f:]
    root_pos = root_pos[start_f:]

    # Trim to max_seconds and resample cleanly to target_fps
    src_fps = bvh.fps
    max_src_frames = max(4, int(round(max_seconds * src_fps)))
    if q_raw.shape[0] > max_src_frames:
        q_raw = q_raw[:max_src_frames]
        root_pos = root_pos[:max_src_frames]

    duration_s = (q_raw.shape[0] - 1) / src_fps
    n_out = max(4, int(round(duration_s * target_fps)) + 1)
    t_src = np.linspace(0.0, duration_s, q_raw.shape[0])
    t_out = np.linspace(0.0, duration_s, n_out)

    q_out = np.column_stack([np.interp(t_out, t_src, q_raw[:, j]) for j in range(NUM_DOFS)])
    q_out = clamp_q(np.nan_to_num(q_out, nan=0.0, posinf=0.0, neginf=0.0))

    r_out = np.column_stack([np.interp(t_out, t_src, root_pos[:, d]) for d in range(3)])
    r_out = np.nan_to_num(r_out, nan=0.0, posinf=0.0, neginf=0.0)
    r_out[:, 0] -= r_out[0, 0]
    r_out[:, 2] -= r_out[0, 2]

    dt = duration_s / max(1, n_out - 1) if duration_s > 0 else (1.0 / target_fps)
    dq_out = np.gradient(q_out, dt, axis=0)
    r_vel = np.gradient(r_out, dt, axis=0)

    ke_proxy = np.sum(dq_out ** 2, axis=1)
    peak_idx = int(np.argmax(ke_proxy))
    mid_idx = n_out // 2
    seed_states = {
        "initial": [round(float(x), 4) for x in q_out[0]],
        "peak_action": [round(float(x), 4) for x in q_out[peak_idx]],
        "mid_cycle": [round(float(x), 4) for x in q_out[mid_idx]],
    }

    horiz_speed = np.sqrt(r_vel[:, 0] ** 2 + r_vel[:, 2] ** 2)
    upper_idx = [DOF_INDEX[k] for k in ("shoulder_l_pitch", "shoulder_l_roll", "shoulder_r_pitch", "shoulder_r_roll", "elbow_l", "elbow_r")]
    lower_idx = [DOF_INDEX[k] for k in ("hip_l_pitch", "hip_r_pitch", "knee_l", "knee_r", "ankle_l", "ankle_r")]
    upper_energy = float(np.mean(np.sum(dq_out[:, upper_idx] ** 2, axis=1)))
    lower_energy = float(np.mean(np.sum(dq_out[:, lower_idx] ** 2, axis=1)))
    knee_mean = float(0.5 * (np.mean(q_out[:, DOF_INDEX["knee_l"]]) + np.mean(q_out[:, DOF_INDEX["knee_r"]])))
    waist_bend = float(np.mean(np.abs(q_out[:, DOF_INDEX["waist_pitch"]])))
    root_y_mean = float(np.mean(r_out[:, 1]))
    root_y_min = float(np.min(r_out[:, 1]))
    total_disp = float(np.linalg.norm(r_out[-1, [0, 2]] - r_out[0, [0, 2]]))

    features = {
        "mean_horiz_speed": round(float(np.mean(horiz_speed)), 4),
        "max_horiz_speed": round(float(np.max(horiz_speed)), 4),
        "total_displacement": round(total_disp, 4),
        "root_y_mean": round(root_y_mean, 4),
        "root_y_min": round(root_y_min, 4),
        "upper_energy": round(upper_energy, 4),
        "lower_energy": round(lower_energy, 4),
        "upper_lower_ratio": round(upper_energy / (lower_energy + 1e-3), 4),
        "knee_flex_mean": round(knee_mean, 4),
        "waist_bend_mean": round(waist_bend, 4),
        "arm_raise_score": round(float(-0.5 * (np.mean(q_out[:, DOF_INDEX["shoulder_l_pitch"]]) + np.mean(q_out[:, DOF_INDEX["shoulder_r_pitch"]]))), 4),
    }

    return RetargetedClip(
        clip_id=clip_id,
        description=description,
        source_file=bvh.source_path,
        source_url=source_url,
        fps=float(target_fps),
        duration_s=round(float(duration_s), 4),
        q=q_out,
        dq=dq_out,
        root_pos=r_out,
        root_vel=r_vel,
        seed_states=seed_states,
        features=features,
    )
