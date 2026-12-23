"""Matrix-style Skill Pack builder, verifier, and loader (MIT, original)."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any
import numpy as np

from .body_dofs import DOF_LOWER, DOF_NAMES, DOF_UPPER, NUM_DOFS
from .bvh_parser import parse_bvh
from .retarget import retarget_bvh_to_20dof

PACKAGE_DIR = Path(__file__).resolve().parent
RAW_CMU_DIR = PACKAGE_DIR / "raw" / "cmu_bvh"
PACKS_DIR = PACKAGE_DIR / "packs"

CMU_LICENSE = "Public / Free for research and commercial projects (CMU Graphics Lab; cgspeed BVH conversion unrestricted)"
CMU_LICENSE_URL = "http://mocap.cs.cmu.edu/"
CMU_ATTRIBUTION = (
    "The data used in this project was obtained from mocap.cs.cmu.edu. "
    "The database was created with funding from NSF EIA-0196217. "
    "MotionBuilder-friendly BVH conversion by Bruce Hahne (cgspeed.com), mirrored at una-dinosauria/cmu-mocap."
)
CMU_RAW_BASE = "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data"

PACK_CATALOG: dict[str, dict[str, Any]] = {
    "locomotion": {
        "description": "Upright walking, jogging, sprinting, jumping/balancing, and floor get-up transitions.",
        "goal_tags": ["walk", "run", "balance", "getup", "locomotion"],
        "clips": [
            ("002", "02_01", "walk"),
            ("002", "02_03", "run/jog"),
            ("002", "02_04", "jump, balance"),
            ("007", "07_01", "walk (steady gait)"),
            ("009", "09_01", "run"),
            ("111", "111_06", "Get up from floor"),
        ],
    },
    "combat_ufc": {
        "description": "Boxing combinations, punches, kicks, combat footwork, and strike transitions.",
        "goal_tags": ["combat", "ufc", "punch", "kick", "boxing", "guard"],
        "clips": [
            ("002", "02_05", "punch/strike"),
            ("013", "13_17", "boxing"),
            ("014", "14_01", "boxing"),
            ("074", "74_03", "kick"),
            ("076", "76_01", "walk backwards then attack with a punch"),
            ("111", "111_19", "Punch Kick"),
        ],
    },
    "tactical_fps": {
        "description": "COD-style tactical shooting stances, lateral strafing, sprint-ducking, and crawling.",
        "goal_tags": ["tactical", "fps", "shoot", "strafe", "crouch", "crawl"],
        "clips": [
            ("079", "79_96", "shooting a gun"),
            ("080", "80_03", "shooting a gun"),
            ("083", "83_33", "sidestep to right then back to left"),
            ("127", "127_13", "Run Side Step Left"),
            ("127", "127_29", "Run Duck Underneath"),
            ("111", "111_03", "Crawling"),
        ],
    },
    "vr_interact": {
        "description": "VR-style reaching, grabbing, waving, pointing, seated/stool transitions, and object manipulation.",
        "goal_tags": ["vr", "reach", "grab", "wave", "sit", "interact"],
        "clips": [
            ("002", "02_06", "bend over, scoop up, rise, lift arm"),
            ("013", "13_01", "sit on high stool, stand up"),
            ("013", "13_07", "unscrew bottlecap, drink soda"),
            ("013", "13_10", "jump up to grab, reach for, tiptoe"),
            ("013", "13_27", "direct traffic, wave, point"),
            ("015", "15_06", "lean forward, reach for"),
        ],
    },
}


@dataclass
class ClipRecord:
    pack_name: str
    clip_id: str
    description: str
    source_url: str
    fps: float
    duration_s: float
    q: np.ndarray         # (T, 20)
    dq: np.ndarray        # (T, 20)
    root_pos: np.ndarray  # (T, 3)
    root_vel: np.ndarray  # (T, 3)
    seed_states: dict[str, np.ndarray]
    features: dict[str, float]


@dataclass
class SkillPack:
    pack_name: str
    version: str
    description: str
    goal_tags: list[str]
    dof_names: list[str]
    license: str
    license_url: str
    attribution: str
    clips: list[ClipRecord] = field(default_factory=list)

    @property
    def num_clips(self) -> int:
        return len(self.clips)


@dataclass
class SkillBank:
    """Unified Matrix-style loaded bank of one or more SkillPacks ('jacked in')."""
    packs: dict[str, SkillPack]

    @property
    def pack_names(self) -> list[str]:
        return list(self.packs.keys())

    @property
    def all_clips(self) -> list[ClipRecord]:
        out: list[ClipRecord] = []
        for p in self.packs.values():
            out.extend(p.clips)
        return out

    def get_clip(self, clip_id: str) -> ClipRecord:
        for c in self.all_clips:
            if c.clip_id == clip_id:
                return c
        raise KeyError(f"Clip '{clip_id}' not found in loaded SkillBank")


def build_all_packs(
    raw_dir: Path = RAW_CMU_DIR,
    packs_dir: Path = PACKS_DIR,
    target_fps: float = 30.0,
    max_seconds: float = 8.0,
) -> dict[str, Path]:
    """Parse raw CMU BVH files, retarget to 20 DOFs, and save self-contained JSON packs + manifest."""
    packs_dir.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}
    manifest: dict[str, Any] = {
        "version": "1.0",
        "dof_names": DOF_NAMES,
        "num_dofs": NUM_DOFS,
        "packs": {},
    }

    for pack_name, meta in PACK_CATALOG.items():
        clips_json: list[dict[str, Any]] = []
        for subj, clip_id, desc in meta["clips"]:
            bvh_path = raw_dir / f"{clip_id}.bvh"
            if not bvh_path.exists():
                raise FileNotFoundError(f"Missing raw BVH for {pack_name}/{clip_id}: {bvh_path}")
            bvh = parse_bvh(bvh_path)
            src_url = f"{CMU_RAW_BASE}/{subj}/{clip_id}.bvh"
            rc = retarget_bvh_to_20dof(
                bvh,
                clip_id=clip_id,
                description=desc,
                source_url=src_url,
                target_fps=target_fps,
                max_seconds=max_seconds,
            )
            clips_json.append(
                {
                    "clip_id": rc.clip_id,
                    "description": rc.description,
                    "source_file": f"raw/cmu_bvh/{clip_id}.bvh",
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
            )

        payload = {
            "pack_name": pack_name,
            "version": "1.0",
            "description": meta["description"],
            "goal_tags": meta["goal_tags"],
            "dof_names": DOF_NAMES,
            "license": CMU_LICENSE,
            "license_url": CMU_LICENSE_URL,
            "attribution": CMU_ATTRIBUTION,
            "clips": clips_json,
        }
        out_path = packs_dir / f"{pack_name}.json"
        out_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
        written[pack_name] = out_path
        manifest["packs"][pack_name] = {
            "file": f"{pack_name}.json",
            "num_clips": len(clips_json),
            "clip_ids": [c["clip_id"] for c in clips_json],
            "license": CMU_LICENSE,
            "license_url": CMU_LICENSE_URL,
            "attribution": CMU_ATTRIBUTION,
        }

    (packs_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return written


def load_pack(pack_name: str, packs_dir: Path = PACKS_DIR) -> SkillPack:
    """Load one named Matrix-style skill pack from JSON."""
    path = packs_dir / f"{pack_name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Skill pack not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    clips: list[ClipRecord] = []
    for c in data["clips"]:
        clips.append(
            ClipRecord(
                pack_name=data["pack_name"],
                clip_id=c["clip_id"],
                description=c["description"],
                source_url=c["source_url"],
                fps=float(c["fps"]),
                duration_s=float(c["duration_s"]),
                q=np.asarray(c["q"], dtype=np.float64),
                dq=np.asarray(c["dq"], dtype=np.float64),
                root_pos=np.asarray(c["root_pos"], dtype=np.float64),
                root_vel=np.asarray(c["root_vel"], dtype=np.float64),
                seed_states={k: np.asarray(v, dtype=np.float64) for k, v in c["seed_states"].items()},
                features={k: float(v) for k, v in c["features"].items()},
            )
        )
    return SkillPack(
        pack_name=data["pack_name"],
        version=data["version"],
        description=data["description"],
        goal_tags=list(data["goal_tags"]),
        dof_names=list(data["dof_names"]),
        license=data["license"],
        license_url=data["license_url"],
        attribution=data["attribution"],
        clips=clips,
    )


def load_all_packs(packs_dir: Path = PACKS_DIR) -> SkillBank:
    """Load every available skill pack listed in manifest.json."""
    manifest_path = packs_dir / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Pack manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    packs = {name: load_pack(name, packs_dir=packs_dir) for name in manifest["packs"]}
    return SkillBank(packs=packs)


def jack_in(pack_names: list[str] | str = "all", packs_dir: Path = PACKS_DIR) -> SkillBank:
    """Matrix-style 'jack in': load one, several, or all skill packs into a unified SkillBank."""
    if pack_names == "all" or pack_names == ["all"]:
        return load_all_packs(packs_dir=packs_dir)
    names = [pack_names] if isinstance(pack_names, str) else list(pack_names)
    return SkillBank(packs={n: load_pack(n, packs_dir=packs_dir) for n in names})


def verify_pack(pack: SkillPack, tol: float = 1e-3) -> list[str]:
    """Verify pack schema, license metadata, 20-DOF bounds, and absence of NaNs/Infs. Returns list of errors."""
    errs: list[str] = []
    if pack.dof_names != DOF_NAMES:
        errs.append(f"{pack.pack_name}: dof_names mismatch")
    if not pack.license or not pack.attribution:
        errs.append(f"{pack.pack_name}: missing license or attribution")
    if not pack.clips:
        errs.append(f"{pack.pack_name}: no clips")
    for c in pack.clips:
        if c.q.ndim != 2 or c.q.shape[1] != NUM_DOFS:
            errs.append(f"{pack.pack_name}/{c.clip_id}: invalid q shape {c.q.shape}")
            continue
        if c.dq.shape != c.q.shape:
            errs.append(f"{pack.pack_name}/{c.clip_id}: dq shape mismatch")
        if not np.all(np.isfinite(c.q)) or not np.all(np.isfinite(c.dq)):
            errs.append(f"{pack.pack_name}/{c.clip_id}: non-finite values in q/dq")
        if np.any(c.q < DOF_LOWER - tol) or np.any(c.q > DOF_UPPER + tol):
            errs.append(f"{pack.pack_name}/{c.clip_id}: joint angle out of body_spec bounds")
    return errs
