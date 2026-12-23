"""Shared helpers for building Codet-schema 20-DOF skill packs from vetted mocap art packs (MIT, original, Graphy 2).

Read-only use of Codet's /workspace/shared-tools/motion_packs (body_dofs, bvh_parser, retarget). Nothing there is modified.
"""
from __future__ import annotations

import copy
import gzip
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, "/workspace/shared-tools")
from motion_packs.body_dofs import DOF_NAMES, NUM_DOFS  # noqa: E402
from motion_packs.bvh_parser import BVHData, parse_bvh  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
# Graphy 2 retarget_v2 = Codet's retarget.py + shoulder T-pose-offset fix (see ../codet_retarget_arm_fix.diff)
from retarget_v2 import CMU_TO_METERS, RetargetedClip, retarget_bvh_to_20dof  # noqa: E402

KIT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = KIT_DIR / "raw"
PACKS_DIR = KIT_DIR / "packs"

CMU_LICENSE = "Public / Free for research and commercial projects (CMU Graphics Lab; cgspeed BVH conversion unrestricted)"
CMU_LICENSE_URL = "http://mocap.cs.cmu.edu/"
CMU_ATTRIBUTION = (
    "The data used in this project was obtained from mocap.cs.cmu.edu. "
    "The database was created with funding from NSF EIA-0196217. "
    "MotionBuilder-friendly BVH conversion by Bruce Hahne (cgspeed.com), mirrored at una-dinosauria/cmu-mocap."
)
CMU_RAW_BASE = "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data"

STYLE_LICENSE = "CC-BY-4.0 (Creative Commons Attribution 4.0 International)"
STYLE_LICENSE_URL = "https://www.ianxmason.com/100style/"
STYLE_ATTRIBUTION = (
    "The 100STYLE Dataset - Ian Mason (Mason, Starke, Komura 2022, doi:10.1145/3522618), CC BY 4.0. "
    "Retargeted to a 20-DOF body by Graphy 2 (changes made)."
)

QUAT_LICENSE = "CC0-1.0 (Creative Commons Zero v1.0 Universal)"
QUAT_LICENSE_URL = "https://quaternius.com/packs/universalanimationlibrary.html"
QUAT_ATTRIBUTION = (
    "Universal Animation Library (Standard) by Quaternius (quaternius.com), CC0 1.0. "
    "Godot-retargeted UAL1_Standard.glb via codeberg.org/jamesonBradfield/Quaternius_IK_Rigged_with_animations (CC0). "
    "Attribution appreciated, not required."
)


def load_bvh_any(path: Path) -> BVHData:
    """Parse .bvh or .bvh.gz with Codet's parser."""
    path = Path(path)
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f, tempfile.NamedTemporaryFile("w", suffix=".bvh", delete=False) as tmp:
            tmp.write(f.read())
            tmp_path = tmp.name
        bvh = parse_bvh(tmp_path)
        Path(tmp_path).unlink(missing_ok=True)
        bvh.source_path = str(path)
        return bvh
    return parse_bvh(path)


def find_raw(rel_no_ext: str) -> Path:
    for ext in (".bvh", ".bvh.gz"):
        p = RAW_DIR / f"{rel_no_ext}{ext}"
        if p.exists():
            return p
    raise FileNotFoundError(rel_no_ext)


# 100STYLE skeleton -> names Codet's retargeter already understands (CMU/MotionBuilder style)
STYLE_RENAME = {
    "Chest": "LowerBack", "Chest2": "Spine", "Chest3": "Spine1",
    "LeftCollar": "LeftShoulder", "RightCollar": "RightShoulder",
    "LeftShoulder": "LeftArm", "RightShoulder": "RightArm",
    "LeftElbow": "LeftForeArm", "RightElbow": "RightForeArm",
    "LeftWrist": "LeftHand", "RightWrist": "RightHand",
    "LeftHip": "LeftUpLeg", "RightHip": "RightUpLeg",
    "LeftKnee": "LeftLeg", "RightKnee": "RightLeg",
    "LeftAnkle": "LeftFoot", "RightAnkle": "RightFoot",
    "LeftToe": "LeftToeBase", "RightToe": "RightToeBase",
}


def adapt_100style(bvh: BVHData, start_s: float = 2.0, window_s: float = 8.0) -> BVHData:
    """Rename joints, trim a steady window, and prepend a zero-rotation T-pose frame (100STYLE rest = T-pose)."""
    out = copy.deepcopy(bvh)
    for j in out.joints:
        j.name = STYLE_RENAME.get(j.name, j.name)
    out.joint_index = {j.name: i for i, j in enumerate(out.joints)}
    fps = bvh.fps
    a = int(round(start_s * fps))
    b = min(bvh.num_frames, a + int(round(window_s * fps)) + 1)
    frames = out.frames[a:b].copy()
    tpose = frames[0].copy()
    for j in out.joints:
        for ci, ch in enumerate(j.channels):
            if "rotation" in ch.lower():
                tpose[j.channel_start + ci] = 0.0
    out.frames = np.vstack([tpose[None, :], frames])
    return out


def clip_to_json(rc: RetargetedClip, source_file: str, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    d = {
        "clip_id": rc.clip_id,
        "description": rc.description,
        "source_file": source_file,
        "source_url": rc.source_url,
        "fps": rc.fps,
        "duration_s": rc.duration_s,
        "num_frames": int(rc.q.shape[0]),
        "q": np.round(rc.q, 4).tolist(),
        "dq": np.round(rc.dq, 4).tolist(),
        "root_pos": np.round(rc.root_pos, 4).tolist(),
        "root_vel": np.round(rc.root_vel, 4).tolist(),
        "seed_states": rc.seed_states,
        "features": rc.features,
    }
    if extra:
        d.update(extra)
    return d


def write_pack(name: str, description: str, goal_tags: list[str], license_: str, license_url: str, attribution: str, clips: list[dict[str, Any]]) -> Path:
    PACKS_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "pack_name": name,
        "version": "1.0",
        "description": description,
        "goal_tags": goal_tags,
        "dof_names": DOF_NAMES,
        "license": license_,
        "license_url": license_url,
        "attribution": attribution,
        "clips": clips,
    }
    p = PACKS_DIR / f"{name}.json"
    p.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return p


def write_manifest() -> Path:
    manifest: dict[str, Any] = {"version": "1.0", "dof_names": DOF_NAMES, "num_dofs": NUM_DOFS, "packs": {}}
    for p in sorted(PACKS_DIR.glob("*.json")):
        if p.name == "manifest.json":
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        manifest["packs"][d["pack_name"]] = {
            "file": p.name,
            "num_clips": len(d["clips"]),
            "clip_ids": [c["clip_id"] for c in d["clips"]],
            "license": d["license"],
            "license_url": d["license_url"],
            "attribution": d["attribution"],
        }
    out = PACKS_DIR / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return out
