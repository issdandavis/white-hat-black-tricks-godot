"""Verify every new pack with Codet's own loader/verifier, Dispersion and MatrixSurfaceIntegral (read-only on Codet's code). MIT, Graphy 2.

Run: python3 tools/verify_packs.py   -> prints a summary and writes verification_report.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/workspace/shared-tools")
from motion_packs.body_dofs import DOF_LOWER, DOF_NAMES, DOF_UPPER  # noqa: E402
from motion_packs.dispersion import Dispersion  # noqa: E402
from motion_packs.pack_loader import PACKS_DIR as CODET_PACKS, SkillBank, load_pack, verify_pack  # noqa: E402
from motion_packs.trainer_bridge import resample_clip_trajectory  # noqa: E402

KIT = Path(__file__).resolve().parent.parent
PACKS = KIT / "packs"
NEW = ["recovery_getup", "parkour_agility", "stealth_crouch", "campus_social", "universal_game_anims"]
CUSTOM_GOALS = {
    "recovery_getup": "getup",
    "parkour_agility": {"max_horiz_speed": 1.4, "lower_energy": 1.2, "total_displacement": 0.8, "root_y_min": -0.5},
    "stealth_crouch": {"knee_flex_mean": 1.4, "waist_bend_mean": 1.0, "mean_horiz_speed": 0.4, "root_y_mean": -0.6, "upper_energy": -0.4},
    "campus_social": "vr_interact",
    "universal_game_anims": "walk",
}


def surface_report(d: Dispersion) -> dict:
    flux = d.integral.integrate_flux()
    return {
        "goal": d.goal_name,
        "flat_area": round(d.integral.flat_area, 6),
        "warped_surface_area": round(d.integral.integrate_surface(), 6),
        "excess_area": round(flux["excess_area"], 6),
        "weighted_flux": round(flux["weighted_flux"], 6),
        "curvature_integral": round(flux["curvature_integral"], 6),
        "valleys_local": len(d.get_local_valleys()),
        "valleys_nonlocal": len(d.get_nonlocal_valleys()),
        "top_ridge_seeds": [s.get("clip_id") for s in d.sample_seeds(k=3, mode="ridge")],
    }


def main() -> int:
    report: dict = {"packs": {}, "combined": {}}
    errors: list[str] = []
    loaded = {}
    for name in NEW:
        p = load_pack(name, packs_dir=PACKS)
        loaded[name] = p
        errs = verify_pack(p)
        nan = sum(int(np.sum(~np.isfinite(c.q))) + int(np.sum(~np.isfinite(c.dq))) + int(np.sum(~np.isfinite(c.root_pos))) for c in p.clips)
        lim = sum(int(np.sum((c.q < DOF_LOWER - 1e-6) | (c.q > DOF_UPPER + 1e-6))) for c in p.clips)
        frames = sum(c.q.shape[0] for c in p.clips)
        sat = float(np.mean(np.concatenate([((np.abs(c.q - DOF_LOWER) < 1e-4) | (np.abs(c.q - DOF_UPPER) < 1e-4)).ravel() for c in p.clips])))
        # trainer_bridge resample (50 Hz control) must work for every clip
        for c in p.clips:
            q_ref, dq_ref = resample_clip_trajectory(c, control_dt=0.02)
            if not np.all(np.isfinite(q_ref)):
                errs.append(f"{name}/{c.clip_id}: resample non-finite")
        stdv = float(np.mean([np.mean(np.std(c.q, axis=0)) for c in p.clips]))
        d = Dispersion(p, goal=CUSTOM_GOALS[name])
        report["packs"][name] = {
            "num_clips": p.num_clips, "frames": frames, "seconds": round(frames / 30.0, 1),
            "verify_pack_errors": errs, "nan_count": nan, "limit_violations": lim,
            "fraction_at_joint_limit": round(sat, 4), "mean_per_dof_std_rad": round(stdv, 4),
            "dof_names_match": p.dof_names == DOF_NAMES, "license": p.license,
            "dispersion": surface_report(d),
        }
        errors += errs
        if nan or lim:
            errors.append(f"{name}: nan={nan} lim={lim}")
    # Combined bank: Codet's 4 live packs (read-only) + 5 new packs
    codet = {n: load_pack(n, packs_dir=CODET_PACKS) for n in ["locomotion", "combat_ufc", "tactical_fps", "vr_interact"]}
    bank = SkillBank(packs={**codet, **loaded})
    for goal in ["walk", "stand", "crawl", "getup", "combat_ufc", "tactical_fps", "vr_interact"]:
        d = Dispersion(bank, goal=goal)
        report["combined"][goal] = surface_report(d)
    report["combined_bank"] = {"packs": len(bank.packs), "clips": len(bank.all_clips)}
    report["errors"] = errors
    (KIT / "verification_report.json").write_text(json.dumps(report, indent=2))

    print(f"{'pack':22s} clips  sec  NaN lim  sat%   std   goal          flat   warped  excess  valleys(L/NL) top seed")
    for n, r in report["packs"].items():
        s = r["dispersion"]
        print(f"{n:22s} {r['num_clips']:5d} {r['seconds']:5.0f} {r['nan_count']:3d} {r['limit_violations']:3d} {100*r['fraction_at_joint_limit']:5.1f} {r['mean_per_dof_std_rad']:.3f} {str(s['goal']):12s} {s['flat_area']:.3f} {s['warped_surface_area']:.4f} {s['excess_area']:.4f}  {s['valleys_local']}/{s['valleys_nonlocal']}  {s['top_ridge_seeds'][:1]}")
    print("combined bank:", report["combined_bank"])
    for g, s in report["combined"].items():
        print(f"  goal={g:13s} warped={s['warped_surface_area']:.4f} excess={s['excess_area']:.4f} flux={s['weighted_flux']:.4f} curv={s['curvature_integral']:.3f} valleys L/NL={s['valleys_local']}/{s['valleys_nonlocal']} top={s['top_ridge_seeds']}")
    print("ERRORS:", errors if errors else "none")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
