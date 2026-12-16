"""Python mirror of the spec's ArcadeSim contract (section 3.3).

reset(seed, tuning) / step(inputs, dt) / observe() / events() / is_done() / score() / state_hash()
plus two harness extras: outcome() (win + fail reasons once done) and snapshot() (render state, builtin only).
Rules: fixed dt = 1/60, the sim owns its seeded RNG, no wall clock / file / network access.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from . import DT


class SimError(Exception):
    """The sim (builtin or external) failed or broke protocol."""


class ArcadeSim:
    cabinet_id: str = ""

    def reset(self, seed: int, tuning: Optional[Dict[str, Any]] = None) -> None:
        raise NotImplementedError

    def step(self, inputs: Dict[str, Any], dt: float = DT) -> None:
        raise NotImplementedError

    def observe(self) -> Dict[str, Any]:
        raise NotImplementedError

    def events(self) -> List[Dict[str, Any]]:
        raise NotImplementedError

    def is_done(self) -> bool:
        raise NotImplementedError

    def score(self) -> int:
        raise NotImplementedError

    def state_hash(self) -> str:
        raise NotImplementedError

    def outcome(self) -> Optional[Dict[str, Any]]:
        return None

    def snapshot(self) -> Dict[str, Any]:
        raise NotImplementedError("this sim does not expose render snapshots")

    def close(self) -> None:
        pass


MANIFEST_REQUIRED = ["id", "title", "version", "seed_default", "tick_hz", "tunables", "inputs", "obs_schema", "score", "targets"]


def validate_manifest(m: Any) -> List[str]:
    """Return a list of schema problems (empty = valid). Matches the spec's cabinet.json field list."""
    errs: List[str] = []
    if not isinstance(m, dict):
        return ["manifest is not a JSON object"]
    for k in MANIFEST_REQUIRED:
        if k not in m:
            errs.append(f"missing key: {k}")
    if m.get("tick_hz", 60) != 60:
        errs.append(f"tick_hz must be 60 (got {m.get('tick_hz')!r})")
    if "id" in m and (not isinstance(m["id"], str) or not m["id"].replace("_", "").isalnum() or m["id"] != m["id"].lower()):
        errs.append("id must be lower_snake_case")
    for k in ("tunables", "inputs", "obs_schema", "score", "targets"):
        if k in m and not isinstance(m[k], dict):
            errs.append(f"{k} must be an object")
    if isinstance(m.get("inputs"), dict) and not m["inputs"]:
        errs.append("inputs must name at least one action")
    if "seed_default" in m and not isinstance(m["seed_default"], int):
        errs.append("seed_default must be an int")
    return errs
