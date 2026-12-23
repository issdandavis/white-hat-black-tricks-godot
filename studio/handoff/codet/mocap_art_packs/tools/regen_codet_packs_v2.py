"""Regenerate Codet's 4 existing packs with retarget_v2 (shoulder fix) into ../codet_packs_v2/ - read-only on Codet's raw BVHs (MIT, Graphy 2)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from mocap_common import KIT_DIR, clip_to_json, load_bvh_any, retarget_bvh_to_20dof

sys.path.insert(0, "/workspace/shared-tools")
from motion_packs.body_dofs import DOF_INDEX  # noqa: E402
from motion_packs.pack_loader import CMU_ATTRIBUTION, CMU_LICENSE, CMU_LICENSE_URL, CMU_RAW_BASE, PACK_CATALOG, RAW_CMU_DIR, PACKS_DIR  # noqa: E402

OUT = KIT_DIR / "codet_packs_v2"
SH = ["shoulder_l_pitch", "shoulder_l_roll", "shoulder_r_pitch", "shoulder_r_roll"]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    report = {}
    for name, meta in PACK_CATALOG.items():
        old = json.loads((PACKS_DIR / f"{name}.json").read_text())
        old_by = {c["clip_id"]: np.asarray(c["q"]) for c in old["clips"]}
        clips = []
        for subj, cid, desc in meta["clips"]:
            rc = retarget_bvh_to_20dof(load_bvh_any(RAW_CMU_DIR / f"{cid}.bvh"), clip_id=cid, description=desc,
                                       source_url=f"{CMU_RAW_BASE}/{subj}/{cid}.bvh", target_fps=30.0, max_seconds=8.0)
            clips.append(clip_to_json(rc, f"raw/cmu_bvh/{cid}.bvh"))
            q_old = old_by[cid]; q_new = np.round(rc.q, 4)
            idx = [DOF_INDEX[k] for k in SH]
            other = [i for i in range(20) if i not in idx]
            report[cid] = {"shoulder_mean_abs_change_rad": round(float(np.mean(np.abs(q_new[:, idx] - q_old[:, idx]))), 4),
                           "other_dofs_max_abs_change_rad": round(float(np.max(np.abs(q_new[:, other] - q_old[:, other]))), 4)}
        payload = dict(old); payload["clips"] = clips; payload["version"] = "1.1"
        payload["description"] = old["description"] + " (v1.1: shoulder retarget fix by Graphy 2)"
        (OUT / f"{name}.json").write_text(json.dumps(payload, separators=(",", ":")))
    man = json.loads((PACKS_DIR / "manifest.json").read_text())
    (OUT / "manifest.json").write_text(json.dumps(man, indent=2))
    (OUT / "shoulder_fix_report.json").write_text(json.dumps(report, indent=2))
    vals = [v["shoulder_mean_abs_change_rad"] for v in report.values()]
    print(f"regenerated 4 packs / {len(report)} clips; shoulder mean|dq| = {np.mean(vals):.3f} rad (max clip {max(vals):.3f}); other DOFs max change = {max(v['other_dofs_max_abs_change_rad'] for v in report.values())}")


if __name__ == "__main__":
    main()
