#!/usr/bin/env python3
"""Deterministic closed-loop A/B evaluation: skatepark ML-ON vs ML-OFF.

MIT License (original work for White Hat, Black Tricks).

Courses: flat_cruise, bumpy_coping, banked_carve, trick_landing. Also reports Graphy 2's
current ml_path_bend_policy.json on the same courses as a reference (read-only).

Usage (from /workspace/shared-tools):
    python3 -m skatepark_ml.eval_skatepark_ab [--policy PATH] [--out PATH]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

try:
    from .courses import make_courses
    from .policy import PolicyRunner, gdscript_reference_forward, load_policy
    from .sim import rollout
except ImportError:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from skatepark_ml.courses import make_courses
    from skatepark_ml.policy import PolicyRunner, gdscript_reference_forward, load_policy
    from skatepark_ml.sim import rollout

HERE = Path(__file__).resolve().parent
DEFAULT_POLICY = HERE / "artifacts" / "ml_path_bend_policy_skatepark.json"
DEFAULT_OUT = HERE / "artifacts" / "skatepark_ab_metrics.json"
GRAPHY_POLICY = Path("/workspace/ml-locomotion-skate/ml/ml_path_bend_policy.json")  # read-only reference

# Metrics where lower is better and which must improve with ML on.
CHECK_METRICS = {
    "flat_cruise": ["lateral_err_m", "heading_err_deg"],
    "bumpy_coping": ["lateral_err_m", "heading_err_deg", "board_gap_m", "board_chatter_mps"],
    "banked_carve": ["lateral_err_m", "heading_err_deg", "board_gap_m"],
    "trick_landing": ["lateral_err_m", "heading_err_deg", "board_gap_m", "landing_shock_mps",
                      "landing_lateral_err_m"],
}


def _gdscript_predictor(policy: dict[str, Any]):
    """Predict through the scalar ml_path_bender.gd math (float32), so metrics match Godot."""
    from .policy import OUTPUT_NAMES
    try:
        from . import policy as _p  # noqa: F401
    except ImportError:
        pass

    def f(x):
        x = np.atleast_2d(x)
        return np.array([[gdscript_reference_forward(policy, row)[n] for n in OUTPUT_NAMES] for row in x])
    return f


def _pct(off: float, on: float):
    if off == 0:
        return None
    return round(100.0 * (on - off) / off, 1)


def evaluate(policy_path: Path = DEFAULT_POLICY, seeds=(0, 1, 2), include_graphy: bool = True,
             gdscript_math: bool = True) -> dict[str, Any]:
    pol = load_policy(policy_path)
    pred = _gdscript_predictor(pol) if gdscript_math else PolicyRunner(pol)
    gpred = None
    if include_graphy and GRAPHY_POLICY.exists():
        gpred = PolicyRunner(load_policy(GRAPHY_POLICY))
    courses = make_courses()
    out: dict[str, Any] = {
        "schema": "skatepark_ab_metrics/v1",
        "policy": str(policy_path),
        "inference": "ml_path_bender.gd scalar float32 math" if gdscript_math else "numpy float64",
        "simulation": "deterministic 60 Hz kinematic proxy of LocomotionSkateController steering law (not a Godot physics run)",
        "seeds": list(seeds),
        "courses": {},
    }
    all_pass = True
    for name, c in courses.items():
        rows = {"ml_off": [], "ml_on": [], "graphy_reference": []}
        for sd in seeds:
            lat0 = 0.16 + 0.02 * sd
            hdg0 = -0.14 - 0.01 * sd
            rows["ml_off"].append(rollout(c, None, False, lat0, hdg0, sd))
            rows["ml_on"].append(rollout(c, pred, True, lat0, hdg0, sd))
            if gpred is not None:
                rows["graphy_reference"].append(rollout(c, gpred, True, lat0, hdg0, sd))
        agg = {}
        for k, lst in rows.items():
            if not lst:
                continue
            keys = [kk for kk in lst[0] if kk != "steps"]
            agg[k] = {}
            for kk in keys:
                vals = [r[kk] for r in lst if r[kk] is not None]
                agg[k][kk] = round(float(np.mean(vals)), 4) if vals else None
        checks = {}
        for m in CHECK_METRICS[name]:
            off, on = agg["ml_off"][m], agg["ml_on"][m]
            ok = on < off
            checks[m] = {"ml_off": off, "ml_on": on, "change_pct": _pct(off, on), "improved": bool(ok)}
            all_pass = all_pass and ok
        out["courses"][name] = {
            "description": c.description, "speed_mps": c.speed, "length_m": c.length_m,
            "metrics": agg, "checks": checks,
        }
    out["all_checks_improved"] = bool(all_pass)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Closed-loop skatepark A/B evaluation")
    ap.add_argument("--policy", type=Path, default=DEFAULT_POLICY)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--no-graphy", action="store_true")
    a = ap.parse_args(argv)
    if str(a.out.resolve()).startswith("/workspace/ml-locomotion-skate"):
        raise SystemExit("refusing to write inside Graphy 2's folder")
    res = evaluate(a.policy, include_graphy=not a.no_graphy)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    for name, c in res["courses"].items():
        print(f"== {name}: {c['description']}")
        for m, chk in c["checks"].items():
            ref = c["metrics"].get("graphy_reference", {}).get(m)
            print(f"   {m:24s} off={chk['ml_off']:<8} on={chk['ml_on']:<8} ({chk['change_pct']}%)"
                  f" graphy_ref={ref} {'OK' if chk['improved'] else 'NOT IMPROVED'}")
        if name == "trick_landing":
            for k in ("ml_off", "ml_on", "graphy_reference"):
                if k in c["metrics"]:
                    print(f"   post_landing_recovery_s [{k}] = {c['metrics'][k].get('post_landing_recovery_s')}")
    print("saved", a.out, "all_checks_improved =", res["all_checks_improved"])
    return 0 if res["all_checks_improved"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
