"""Clean, dependency-light BVH parser and rotation-matrix helper (MIT, original)."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import numpy as np


@dataclass
class BVHJoint:
    name: str
    parent: int  # -1 for root
    offset: np.ndarray  # (3,)
    channels: list[str] = field(default_factory=list)
    channel_start: int = 0
    children: list[int] = field(default_factory=list)


@dataclass
class BVHData:
    joints: list[BVHJoint]
    joint_index: dict[str, int]
    frame_time: float
    frames: np.ndarray  # (num_frames, num_channels)
    source_path: str = ""

    @property
    def fps(self) -> float:
        return 1.0 / self.frame_time if self.frame_time > 0 else 30.0

    @property
    def num_frames(self) -> int:
        return int(self.frames.shape[0])

    def joint_channel_values(self, joint_name: str) -> tuple[list[str], np.ndarray]:
        """Return (channel_names, values[T, C]) for a named joint."""
        idx = self.joint_index[joint_name]
        j = self.joints[idx]
        c = len(j.channels)
        return j.channels, self.frames[:, j.channel_start : j.channel_start + c]


def _rot_x(a: np.ndarray) -> np.ndarray:
    c, s = np.cos(a), np.sin(a)
    r = np.zeros(a.shape + (3, 3), dtype=np.float64)
    r[..., 0, 0] = 1.0
    r[..., 1, 1] = c
    r[..., 1, 2] = -s
    r[..., 2, 1] = s
    r[..., 2, 2] = c
    return r


def _rot_y(a: np.ndarray) -> np.ndarray:
    c, s = np.cos(a), np.sin(a)
    r = np.zeros(a.shape + (3, 3), dtype=np.float64)
    r[..., 1, 1] = 1.0
    r[..., 0, 0] = c
    r[..., 0, 2] = s
    r[..., 2, 0] = -s
    r[..., 2, 2] = c
    return r


def _rot_z(a: np.ndarray) -> np.ndarray:
    c, s = np.cos(a), np.sin(a)
    r = np.zeros(a.shape + (3, 3), dtype=np.float64)
    r[..., 2, 2] = 1.0
    r[..., 0, 0] = c
    r[..., 0, 1] = -s
    r[..., 1, 0] = s
    r[..., 1, 1] = c
    return r


def euler_channels_to_matrices(channels: list[str], values_deg: np.ndarray) -> np.ndarray:
    """Compose BVH intrinsic Euler rotation channels (in degrees) into (T, 3, 3) matrices.

    In BVH, channel order e.g. [Zrotation, Yrotation, Xrotation] means R = Rz @ Ry @ Rx.
    """
    t = values_deg.shape[0]
    r = np.broadcast_to(np.eye(3, dtype=np.float64), (t, 3, 3)).copy()
    for ci, ch in enumerate(channels):
        cl = ch.lower()
        if "rotation" not in cl:
            continue
        ang = np.deg2rad(values_deg[:, ci])
        if cl.startswith("x"):
            r = r @ _rot_x(ang)
        elif cl.startswith("y"):
            r = r @ _rot_y(ang)
        elif cl.startswith("z"):
            r = r @ _rot_z(ang)
    return r


def matrix_to_euler_xzy(r: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Decompose (T, 3, 3) rotation matrices into intrinsic XZY Euler angles: R = Rx @ Rz @ Ry.

    Matches EmbodiedBodySpec.EULER_ORDER_XZY:
      R = [[ cy*cz, -sz, sy*cz],
           [ cx*cy*sz + sx*sy, cx*cz, cx*sy*sz - sx*cy],
           [ sx*cy*sz - cx*sy, sx*cz, sx*sy*sz + cx*cy]]
    Returns (rx, rz, ry) each of shape (T,).
    """
    sz = np.clip(-r[..., 0, 1], -1.0, 1.0)
    rz = np.arcsin(sz)
    cz = np.cos(rz)
    gimbal = np.abs(cz) < 1e-6

    rx = np.arctan2(r[..., 2, 1], r[..., 1, 1])
    ry = np.arctan2(r[..., 0, 2], r[..., 0, 0])

    if np.any(gimbal):
        rx_g = np.arctan2(-r[..., 1, 2], r[..., 2, 2])
        rx = np.where(gimbal, rx_g, rx)
        ry = np.where(gimbal, 0.0, ry)
    return rx, rz, ry


def parse_bvh(path: str | Path) -> BVHData:
    """Parse a standard BVH motion capture file."""
    p = Path(path)
    text = p.read_text(encoding="utf-8", errors="replace")
    if "MOTION" not in text:
        raise ValueError(f"BVH file missing MOTION section: {p}")

    hier_text, motion_text = text.split("MOTION", 1)
    joints: list[BVHJoint] = []
    joint_index: dict[str, int] = {}
    stack: list[int] = []
    in_end_site = False
    ch_cursor = 0

    for raw_line in hier_text.splitlines():
        line = raw_line.strip()
        if not line or line == "HIERARCHY":
            continue
        tokens = line.split()
        kw = tokens[0]
        if kw in ("ROOT", "JOINT"):
            name = " ".join(tokens[1:])
            parent = stack[-1] if stack else -1
            idx = len(joints)
            j = BVHJoint(name=name, parent=parent, offset=np.zeros(3, dtype=np.float64), channel_start=ch_cursor)
            joints.append(j)
            joint_index[name] = idx
            if parent >= 0:
                joints[parent].children.append(idx)
            stack.append(idx)
            in_end_site = False
        elif kw == "End":
            in_end_site = True
            stack.append(-2)
        elif kw == "OFFSET":
            if not in_end_site and stack and stack[-1] >= 0:
                joints[stack[-1]].offset = np.array([float(tokens[1]), float(tokens[2]), float(tokens[3])], dtype=np.float64)
        elif kw == "CHANNELS":
            n = int(tokens[1])
            chs = tokens[2 : 2 + n]
            if not in_end_site and stack and stack[-1] >= 0:
                joints[stack[-1]].channels = chs
                joints[stack[-1]].channel_start = ch_cursor
            ch_cursor += n
        elif kw == "}":
            if stack:
                popped = stack.pop()
                if popped == -2:
                    in_end_site = False

    frame_time = 1.0 / 30.0
    expected_frames = None
    frame_rows: list[list[float]] = []

    for raw_line in motion_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("Frames:"):
            expected_frames = int(line.split(":", 1)[1].strip())
        elif line.startswith("Frame Time:"):
            frame_time = float(line.split(":", 1)[1].strip())
        else:
            vals = [float(x) for x in line.split()]
            if len(vals) == ch_cursor:
                frame_rows.append(vals)

    if not frame_rows:
        raise ValueError(f"No valid motion frames parsed from {p}")

    frames = np.asarray(frame_rows, dtype=np.float64)
    if expected_frames is not None and frames.shape[0] > expected_frames:
        frames = frames[:expected_frames]

    return BVHData(
        joints=joints,
        joint_index=joint_index,
        frame_time=frame_time,
        frames=frames,
        source_path=str(p),
    )
