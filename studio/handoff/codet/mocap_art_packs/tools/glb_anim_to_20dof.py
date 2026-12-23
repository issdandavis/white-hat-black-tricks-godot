"""glb_anim_to_20dof.py - convert glTF/GLB skeletal animation clips into Codet's 20-DOF skill-pack schema (MIT, original, Graphy 2).

Pure numpy (no pygltflib/trimesh). Pipeline per clip:
  1. Sample every animated node's TRS at 30 Hz (LINEAR = lerp/nlerp, STEP, CUBICSPLINE value-only) and run FK to world space.
  2. Reference pose = the file's T-pose clip (e.g. Quaternius 'A_TPose') or the node rest pose.
  3. World-aligned deltas W_j = G_j(t) G_j(ref)^-1, corrected so the reference becomes a clean T-pose
     (arms along +-X, legs along -Y, facing +Z), then BVH-style locals L_j = W_parent^-1 W_j.
  4. Write a synthetic CMU-named BVHData (frame 0 = T-pose) and hand it to Codet's own
     retarget_v2.retarget_bvh_to_20dof (Codet's retarget.py + the shoulder fix), so the 20-DOF math matches Codet's.

Bone maps included: Unreal/Quaternius UAL (pelvis, spine_01, upperarm_l, ...), Godot SkeletonProfileHumanoid
(Hips, Spine, Chest, LeftUpperArm, ...) and Mixamo (mixamorig:Hips, ...).

CLI:
  python3 glb_anim_to_20dof.py raw/quaternius_ual/UAL1_Standard.glb --list
  python3 glb_anim_to_20dof.py IN.glb [IN2.glb ...] --pack-name universal_game_anims --out packs/universal_game_anims.json
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, "/workspace/shared-tools")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion_packs.bvh_parser import BVHData, BVHJoint, euler_channels_to_matrices  # noqa: E402
from retarget_v2 import retarget_bvh_to_20dof  # noqa: E402  (Codet's retarget + shoulder fix)

# CMU-style target joint -> candidate source bone names (first match wins)
BONE_MAP: dict[str, list[str]] = {
    "Hips": ["pelvis", "Hips", "mixamorig:Hips"],
    "LowerBack": ["spine_01", "Spine", "mixamorig:Spine"],
    "Spine": ["spine_02", "Chest", "mixamorig:Spine1"],
    "Spine1": ["spine_03", "UpperChest", "mixamorig:Spine2"],
    "Neck": ["neck_01", "Neck", "mixamorig:Neck"],
    "Head": ["Head", "head", "mixamorig:Head"],
    "LeftShoulder": ["clavicle_l", "LeftShoulder", "mixamorig:LeftShoulder"],
    "LeftArm": ["upperarm_l", "LeftUpperArm", "mixamorig:LeftArm"],
    "LeftForeArm": ["lowerarm_l", "LeftLowerArm", "mixamorig:LeftForeArm"],
    "LeftHand": ["hand_l", "LeftHand", "mixamorig:LeftHand"],
    "RightShoulder": ["clavicle_r", "RightShoulder", "mixamorig:RightShoulder"],
    "RightArm": ["upperarm_r", "RightUpperArm", "mixamorig:RightArm"],
    "RightForeArm": ["lowerarm_r", "RightLowerArm", "mixamorig:RightForeArm"],
    "RightHand": ["hand_r", "RightHand", "mixamorig:RightHand"],
    "LeftUpLeg": ["thigh_l", "LeftUpperLeg", "mixamorig:LeftUpLeg"],
    "LeftLeg": ["calf_l", "LeftLowerLeg", "mixamorig:LeftLeg"],
    "LeftFoot": ["foot_l", "LeftFoot", "mixamorig:LeftFoot"],
    "LeftToeBase": ["ball_l", "LeftToes", "mixamorig:LeftToeBase"],
    "RightUpLeg": ["thigh_r", "RightUpperLeg", "mixamorig:RightUpLeg"],
    "RightLeg": ["calf_r", "RightLowerLeg", "mixamorig:RightLeg"],
    "RightFoot": ["foot_r", "RightFoot", "mixamorig:RightFoot"],
    "RightToeBase": ["ball_r", "RightToes", "mixamorig:RightToeBase"],
}
# CMU-style hierarchy for the synthetic BVH (parent of each target joint)
TARGET_PARENT: dict[str, str | None] = {
    "Hips": None, "LowerBack": "Hips", "Spine": "LowerBack", "Spine1": "Spine", "Neck": "Spine1", "Head": "Neck",
    "LeftShoulder": "Spine1", "LeftArm": "LeftShoulder", "LeftForeArm": "LeftArm", "LeftHand": "LeftForeArm",
    "RightShoulder": "Spine1", "RightArm": "RightShoulder", "RightForeArm": "RightArm", "RightHand": "RightForeArm",
    "LeftUpLeg": "Hips", "LeftLeg": "LeftUpLeg", "LeftFoot": "LeftLeg", "LeftToeBase": "LeftFoot",
    "RightUpLeg": "Hips", "RightLeg": "RightUpLeg", "RightFoot": "RightLeg", "RightToeBase": "RightFoot",
}
# Segments whose reference direction is snapped to the canonical T-pose: (bone, child, target dir, bones that share the fix)
TPOSE_FIX = [
    ("LeftArm", "LeftForeArm", (1.0, 0.0, 0.0), ["LeftArm", "LeftForeArm", "LeftHand"]),
    ("RightArm", "RightForeArm", (-1.0, 0.0, 0.0), ["RightArm", "RightForeArm", "RightHand"]),
    ("LeftUpLeg", "LeftLeg", (0.0, -1.0, 0.0), ["LeftUpLeg", "LeftLeg"]),
    ("RightUpLeg", "RightLeg", (0.0, -1.0, 0.0), ["RightUpLeg", "RightLeg"]),
]
COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


# ---------------- glTF reading ----------------
def load_gltf(path: Path) -> tuple[dict[str, Any], bytes]:
    data = path.read_bytes()
    if data[:4] == b"glTF":
        off, gj, binc = 12, None, b""
        while off < len(data):
            ln, typ = struct.unpack("<II", data[off:off + 8])
            chunk = data[off + 8: off + 8 + ln]
            if typ == 0x4E4F534A:
                gj = json.loads(chunk)
            elif typ == 0x004E4942:
                binc = chunk
            off += 8 + ln
        return gj, binc
    gj = json.loads(data)
    uri = gj["buffers"][0]["uri"]
    return gj, (path.parent / uri).read_bytes()


def accessor(g: dict[str, Any], binc: bytes, idx: int) -> np.ndarray:
    a = g["accessors"][idx]
    bv = g["bufferViews"][a["bufferView"]]
    dt = np.dtype(COMP[a["componentType"]])
    nc = NCOMP[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0) or dt.itemsize * nc
    cnt = a["count"]
    raw = np.frombuffer(binc, dtype=np.uint8, count=stride * (cnt - 1) + dt.itemsize * nc, offset=start)
    out = np.lib.stride_tricks.as_strided(raw.view(np.uint8), shape=(cnt, dt.itemsize * nc), strides=(stride, 1)).copy()
    arr = out.view(dt).reshape(cnt, nc).astype(np.float64)
    if a.get("normalized") and dt != np.float32:
        arr /= np.iinfo(dt).max
    return arr


def quat_to_mat(q: np.ndarray) -> np.ndarray:
    q = q / (np.linalg.norm(q, axis=-1, keepdims=True) + 1e-12)
    x, y, z, w = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    m = np.empty(q.shape[:-1] + (3, 3))
    m[..., 0, 0] = 1 - 2 * (y * y + z * z); m[..., 0, 1] = 2 * (x * y - z * w); m[..., 0, 2] = 2 * (x * z + y * w)
    m[..., 1, 0] = 2 * (x * y + z * w); m[..., 1, 1] = 1 - 2 * (x * x + z * z); m[..., 1, 2] = 2 * (y * z - x * w)
    m[..., 2, 0] = 2 * (x * z - y * w); m[..., 2, 1] = 2 * (y * z + x * w); m[..., 2, 2] = 1 - 2 * (x * x + y * y)
    return m


def sample_channel(times: np.ndarray, vals: np.ndarray, interp: str, t: np.ndarray, is_quat: bool) -> np.ndarray:
    times = times.reshape(-1)
    if interp == "CUBICSPLINE":
        vals = vals.reshape(len(times), 3, -1)[:, 1, :]
    if len(times) == 1:
        return np.repeat(vals[:1], len(t), axis=0)
    if interp == "STEP":
        idx = np.clip(np.searchsorted(times, t, side="right") - 1, 0, len(times) - 1)
        return vals[idx]
    i1 = np.clip(np.searchsorted(times, t, side="right"), 1, len(times) - 1)
    i0 = i1 - 1
    u = np.clip((t - times[i0]) / np.maximum(times[i1] - times[i0], 1e-9), 0.0, 1.0)[:, None]
    a, b = vals[i0], vals[i1]
    if is_quat:
        b = np.where(np.sum(a * b, axis=1, keepdims=True) < 0, -b, b)
        out = (1 - u) * a + u * b
        return out / (np.linalg.norm(out, axis=1, keepdims=True) + 1e-12)
    return (1 - u) * a + u * b


class GLBAnimSource:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.g, self.bin = load_gltf(self.path)
        self.nodes = self.g["nodes"]
        self.parent = {c: i for i, n in enumerate(self.nodes) for c in n.get("children", [])}
        self.name_to_node = {n.get("name", f"node{i}"): i for i, n in enumerate(self.nodes)}
        self.anims = {a.get("name", f"anim{i}"): a for i, a in enumerate(self.g.get("animations", []))}
        self.order = self._topo()
        self.bone = {}
        for tgt, cands in BONE_MAP.items():
            for c in cands:
                if c in self.name_to_node:
                    self.bone[tgt] = self.name_to_node[c]
                    break

    def _topo(self) -> list[int]:
        order, seen = [], set()
        def visit(i: int) -> None:
            if i in seen:
                return
            if i in self.parent:
                visit(self.parent[i])
            seen.add(i); order.append(i)
        for i in range(len(self.nodes)):
            visit(i)
        return order

    def duration(self, name: str) -> float:
        a = self.anims[name]
        return max(float(np.max(accessor(self.g, self.bin, s["input"]))) for s in a["samplers"])

    def world_pose(self, name: str | None, fps: float = 30.0, t: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
        """Return world rotations (T, N, 3, 3) and positions (T, N, 3) for every node."""
        if t is None:
            dur = self.duration(name) if name else 0.0
            t = np.linspace(0.0, dur, max(2, int(round(dur * fps)) + 1))
        T, N = len(t), len(self.nodes)
        R = np.zeros((T, N, 4)); P = np.zeros((T, N, 3)); S = np.ones((T, N, 3))
        for i, n in enumerate(self.nodes):
            R[:, i] = n.get("rotation", [0, 0, 0, 1]); P[:, i] = n.get("translation", [0, 0, 0]); S[:, i] = n.get("scale", [1, 1, 1])
        if name:
            a = self.anims[name]
            for ch in a["channels"]:
                node = ch["target"].get("node")
                if node is None:
                    continue
                s = a["samplers"][ch["sampler"]]
                ti = accessor(self.g, self.bin, s["input"]); vo = accessor(self.g, self.bin, s["output"])
                path = ch["target"]["path"]; interp = s.get("interpolation", "LINEAR")
                if path == "rotation":
                    R[:, node] = sample_channel(ti, vo, interp, t, True)
                elif path == "translation":
                    P[:, node] = sample_channel(ti, vo, interp, t, False)
                elif path == "scale":
                    S[:, node] = sample_channel(ti, vo, interp, t, False)
        Rl = quat_to_mat(R)
        GR = np.zeros((T, N, 3, 3)); GP = np.zeros((T, N, 3)); GS = np.ones((T, N, 3))
        for i in self.order:
            p = self.parent.get(i)
            if p is None:
                GR[:, i] = Rl[:, i]; GP[:, i] = P[:, i]; GS[:, i] = S[:, i]
            else:
                GP[:, i] = GP[:, p] + np.einsum("tij,tj->ti", GR[:, p], GS[:, p] * P[:, i])
                GR[:, i] = GR[:, p] @ Rl[:, i]; GS[:, i] = GS[:, p] * S[:, i]
        return GR, GP


def _rot_between(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = float(np.dot(a, b))
    if c < -0.999999:
        axis = np.cross(a, [1, 0, 0]) if abs(a[0]) < 0.9 else np.cross(a, [0, 1, 0])
        axis /= np.linalg.norm(axis)
        return 2 * np.outer(axis, axis) - np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1 + c)


def mat_to_euler_zxy_deg(m: np.ndarray) -> np.ndarray:
    """Decompose R = Rz @ Rx @ Ry (BVH channel order Zrotation Xrotation Yrotation) -> degrees (T, 3) as [z, x, y]."""
    sx = np.clip(m[..., 2, 1], -1.0, 1.0)
    x = np.arcsin(sx)
    z = np.arctan2(-m[..., 0, 1], m[..., 1, 1])
    y = np.arctan2(-m[..., 2, 0], m[..., 2, 2])
    return np.rad2deg(np.stack([z, x, y], axis=-1))


def build_synthetic_bvh(src: GLBAnimSource, anim: str, ref_anim: str | None, fps: float = 30.0) -> BVHData:
    missing = [k for k in ("Hips", "LowerBack", "LeftArm", "LeftForeArm", "RightArm", "RightForeArm", "LeftUpLeg", "LeftLeg", "RightUpLeg", "RightLeg") if k not in src.bone]
    if missing:
        raise ValueError(f"{src.path.name}: bone map missing {missing}")
    GR, GP = src.world_pose(anim, fps)
    if ref_anim:
        RR, RP = src.world_pose(ref_anim, fps, t=np.array([0.0]))
    else:
        RR, RP = src.world_pose(None, fps, t=np.array([0.0]))
    RR, RP = RR[0], RP[0]
    b = src.bone
    # Facing: toes forward in reference; character must face +Z with left = +X (Codet's body frame)
    fwd = np.zeros(3)
    for foot, toe in (("LeftFoot", "LeftToeBase"), ("RightFoot", "RightToeBase")):
        if foot in b and toe in b:
            fwd += RP[b[toe]] - RP[b[foot]]
    fwd[1] = 0.0
    left = RP[b["LeftUpLeg"]] - RP[b["RightUpLeg"]]; left[1] = 0.0
    if np.linalg.norm(fwd) < 1e-6:
        fwd = np.cross(left, [0, 1, 0])
    fwd /= np.linalg.norm(fwd)
    yaw = np.arctan2(fwd[0], fwd[2])  # rotate world so fwd -> +Z
    c, s = np.cos(-yaw), np.sin(-yaw)
    A = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    GR = np.einsum("ij,tnjk->tnik", A, GR); GP = np.einsum("ij,tnj->tni", A, GP)
    RR = np.einsum("ij,njk->nik", A, RR); RP = np.einsum("ij,nj->ni", A, RP)

    names = list(TARGET_PARENT.keys())
    # Map targets that are missing (e.g. no clavicle) to their parent bone so locals become identity
    node_of = {}
    for n in names:
        k = n
        while k not in b:
            k = TARGET_PARENT[k]
        node_of[n] = b[k]
    # Reference -> canonical T-pose corrections
    C = {n: np.eye(3) for n in names}
    for bone, child, tdir, share in TPOSE_FIX:
        d_ref = RP[node_of[child]] - RP[node_of[bone]]
        if np.linalg.norm(d_ref) > 1e-6:
            Cb = _rot_between(np.asarray(tdir), d_ref)  # takes canonical T dir onto reference dir
            for sname in share:
                C[sname] = Cb
    T = GR.shape[0]
    W = {n: np.einsum("tij,jk->tik", GR[:, node_of[n]], RR[node_of[n]].T) @ C[n] for n in names}
    joints, cols = [], []
    for i, n in enumerate(names):
        p = TARGET_PARENT[n]
        pidx = names.index(p) if p else -1
        chans = (["Xposition", "Yposition", "Zposition"] if p is None else []) + ["Zrotation", "Xrotation", "Yrotation"]
        j = BVHJoint(name=n, parent=pidx, offset=np.zeros(3), channels=chans, channel_start=sum(len(jj.channels) for jj in joints))
        if pidx >= 0:
            joints[pidx].children.append(i)
        joints.append(j)
        L = W[n] if p is None else np.einsum("tji,tjk->tik", W[p], W[n])
        eul = mat_to_euler_zxy_deg(L)
        if p is None:
            cols.append(GP[:, node_of[n]])
        cols.append(eul)
    frames = np.concatenate(cols, axis=1)
    # frame 0 = synthetic T-pose (identity rotations, same root position) -> Codet drops it after using it as reference
    t0 = frames[0].copy(); t0[3:] = 0.0
    frames = np.vstack([t0[None], frames])
    return BVHData(joints=joints, joint_index={n: i for i, n in enumerate(names)}, frame_time=1.0 / fps, frames=frames,
                   source_path=str(src.path))


def euler_roundtrip_error() -> float:
    rng = np.random.default_rng(0)
    ang = rng.uniform(-80, 80, size=(200, 3))
    m = euler_channels_to_matrices(["Zrotation", "Xrotation", "Yrotation"], ang)
    back = mat_to_euler_zxy_deg(m)
    m2 = euler_channels_to_matrices(["Zrotation", "Xrotation", "Yrotation"], back)
    return float(np.max(np.abs(m - m2)))


def find_ref_anim(src: GLBAnimSource) -> str | None:
    for n in src.anims:
        if re.search(r"t[_-]?pose", n, re.I):
            return n
    return None


def convert_glb(path: str | Path, include: str | None = None, exclude: str = r"t[_-]?pose", prefix: str | None = None,
                max_seconds: float = 8.0, extra: dict[str, Any] | None = None, source_url: str = "") -> list[dict[str, Any]]:
    from mocap_common import clip_to_json
    src = GLBAnimSource(path)
    ref = find_ref_anim(src)
    prefix = prefix if prefix is not None else Path(path).stem.split("_")[0]
    out = []
    for name in src.anims:
        if exclude and re.search(exclude, name, re.I):
            continue
        if include and not re.search(include, name, re.I):
            continue
        bvh = build_synthetic_bvh(src, name, ref)
        rc = retarget_bvh_to_20dof(bvh, clip_id=f"{prefix}_{name}", description=name.replace("_", " "), source_url=source_url,
                                   target_fps=30.0, max_seconds=max_seconds, drop_tpose_frame0=True, position_scale=1.0)
        rel = f"raw/quaternius_ual/{Path(path).name}#{name}"
        out.append(clip_to_json(rc, rel, extra))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("glb", nargs="+")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--pack-name", default="universal_game_anims")
    ap.add_argument("--out")
    ap.add_argument("--include")
    a = ap.parse_args(argv)
    if a.list:
        for p in a.glb:
            s = GLBAnimSource(p)
            print(p, "bones mapped:", len(s.bone), "/", len(BONE_MAP), "ref:", find_ref_anim(s))
            for n in s.anims:
                print(f"  {n:32s} {s.duration(n):6.2f}s")
        return 0
    from mocap_common import QUAT_ATTRIBUTION, QUAT_LICENSE, QUAT_LICENSE_URL, write_pack
    clips = []
    for p in a.glb:
        clips += convert_glb(p, include=a.include, extra={"source_dataset": "Quaternius UAL", "license": QUAT_LICENSE, "attribution": QUAT_ATTRIBUTION})
    out = write_pack(a.pack_name, "Converted glTF animation clips", ["glb"], QUAT_LICENSE, QUAT_LICENSE_URL, QUAT_ATTRIBUTION, clips)
    print(out, len(clips))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
