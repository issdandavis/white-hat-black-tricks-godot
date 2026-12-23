"""Deterministic morning-to-dusk skatepark session used by the CLI and tests."""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from .engine import SkateparkNPCEngine, export_config

# A scripted demo day. Times are seconds from session start (compressed day).
DEMO_SCRIPT: List[Dict[str, Any]] = [
    {"t": 10.0, "type": "carve_line", "zone": "flatground_warmup"},
    {"t": 20.0, "type": "trick_landed", "trick": "ollie", "zone": "flatground_warmup", "air_height": 0.3, "cleanliness": 0.7},
    {"t": 21.0, "type": "trick_landed", "trick": "ollie", "zone": "flatground_warmup", "air_height": 0.3, "cleanliness": 0.7},
    {"t": 35.0, "type": "bail", "severity": "minor", "zone": "flatground_warmup", "board_flew": False},
    {"t": 60.0, "set_time_of_day": "midday"},
    {"t": 70.0, "type": "trick_landed", "trick": "kickflip", "zone": "rail_bench_overlook", "air_height": 0.6, "cleanliness": 0.85},
    {"t": 72.5, "type": "trick_landed", "trick": "50-50 grind", "zone": "rail_bench_overlook", "air_height": 0.4, "cleanliness": 0.9},
    {"t": 75.0, "type": "trick_landed", "trick": "heel flip", "zone": "rail_bench_overlook", "air_height": 0.7, "cleanliness": 0.9},
    {"t": 75.5, "type": "trick_combo_milestone", "combo": 3, "zone": "rail_bench_overlook", "trick": "rail line"},
    {"t": 90.0, "type": "near_miss", "zone": "boombox_curb"},
    {"t": 100.0, "type": "bail", "severity": "hard", "zone": "bowl_lip", "board_flew": True},
    {"t": 120.0, "set_time_of_day": "golden_hour"},
    {"t": 130.0, "type": "trick_landed", "trick": "frontside air", "zone": "bowl_lip", "air_height": 1.8, "cleanliness": 0.95},
    {"t": 133.0, "type": "trick_landed", "trick": "tail slide", "zone": "bowl_lip", "air_height": 0.8, "cleanliness": 0.9},
    {"t": 136.0, "type": "trick_landed", "trick": "lien to tail", "zone": "bowl_lip", "air_height": 1.1, "cleanliness": 0.92},
    {"t": 138.0, "type": "trick_combo_milestone", "combo": 5, "zone": "bowl_lip", "trick": "bowl run"},
    {"t": 139.0, "type": "trick_combo_milestone", "combo": 6, "zone": "bowl_lip", "trick": "bowl run"},
    {"t": 150.0, "type": "carve_line", "zone": "ramp_deck"},
    {"t": 160.0, "type": "bail", "severity": "hard", "zone": "ramp_deck", "board_flew": False},
    {"t": 180.0, "set_time_of_day": "dusk"},
    {"t": 190.0, "type": "trick_landed", "trick": "rock and roll", "zone": "bowl_lip", "air_height": 0.9, "cleanliness": 0.8},
    {"t": 200.0, "type": "bail", "severity": "minor", "zone": "rail_bench_overlook", "board_flew": True},
    {"t": 215.0, "type": "near_miss", "zone": "boombox_curb"},
]


def run_session(seed: int = 7, script: Optional[List[Dict[str, Any]]] = None,
                start_phase: str = "morning") -> Dict[str, Any]:
    script = DEMO_SCRIPT if script is None else script
    eng = SkateparkNPCEngine(seed=seed, time_of_day=start_phase)
    timeline: List[Dict[str, Any]] = [{
        "kind": "session_start", "t": 0.0, "phase": start_phase,
        "hangouts": eng.hangout_table(), "crowd": eng.crowd()}]
    for step in script:
        if "set_time_of_day" in step:
            rec = eng.set_time_of_day(step["set_time_of_day"], step.get("t"))
            rec["hangouts"] = eng.hangout_table()
        else:
            rec = eng.handle_event({k: v for k, v in step.items()})
        timeline.append(rec)
    return {"schema_version": export_config()["schema_version"], "seed": seed,
            "start_phase": start_phase, "timeline": timeline, "final_state": eng.snapshot()}


def session_json(seed: int = 7, script=None, start_phase: str = "morning") -> str:
    return json.dumps(run_session(seed, script, start_phase), indent=2, sort_keys=True)
