"""Input-script format for controls_regression: load, validate, compile.

A script is a JSON object (see FORMAT.md). ``compile_script`` turns the human-friendly form
(seconds, ``repeat``/``every``) into the tick-based form the Godot driver plays. Pure stdlib;
no Godot needed, so it is unit-tested with pytest.
License: MIT (original work).
"""
from __future__ import annotations

import copy
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List

FORMAT = "controls-regression/1"
COMPILED_FORMAT = "controls-regression/1"   # the compiled file keeps the same tag; it just has ticks
ID_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

OPS = {
    "press": {"action"}, "release": {"action"},
    "key": {"key"}, "mouse_button": set(), "mouse_motion": set(),
    "joy_axis": {"axis", "value"}, "joy_button": {"button"},
    "set": {"prop", "value"}, "call": {"method"}, "release_all": set(), "note": set(),
}
CONTROLS = ("walk", "sprint", "interact", "camera", "other")
MAX_TICKS = 60 * 120      # a scenario longer than 2 game-minutes is almost certainly a typo
MAX_REPEAT = 10000


class ScriptError(ValueError):
    """The script (or its arguments) is malformed. Maps to exit code 2."""


def load_script(path) -> Dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        raise ScriptError(f"script not found: {p}")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ScriptError(f"invalid JSON in {p}: {e}") from e
    validate_script(data)
    return data


def _need(cond: bool, msg: str) -> None:
    if not cond:
        raise ScriptError(msg)


def _validate_op(op: Any, where: str) -> None:
    _need(isinstance(op, dict), f"{where}: op must be an object")
    kind = op.get("op")
    _need(kind in OPS, f"{where}: unknown op {kind!r} (known: {', '.join(sorted(OPS))})")
    for f in OPS[kind]:
        _need(f in op, f"{where}: op '{kind}' needs '{f}'")
    if kind == "joy_axis":
        _need(isinstance(op["value"], (int, float)) and -1.0 <= op["value"] <= 1.0, f"{where}: joy_axis value must be in [-1, 1]")
    if kind in ("press", "release"):
        _need(isinstance(op["action"], str) and op["action"], f"{where}: action must be a non-empty string")
    if kind == "key":
        _need(isinstance(op["key"], str) and op["key"], f"{where}: key must be a non-empty name such as 'D' or 'Shift'")
    if kind == "mouse_button":
        _need(op.get("button", "right") in ("left", "right", "middle"), f"{where}: button must be left/right/middle")


def _validate_ops(ops: Any, where: str) -> None:
    _need(isinstance(ops, list), f"{where} must be a list")
    for i, op in enumerate(ops):
        _validate_op(op, f"{where}[{i}]")


def validate_script(spec: Any) -> None:
    _need(isinstance(spec, dict), "script must be a JSON object")
    _need(spec.get("format") == FORMAT, f"'format' must be {FORMAT!r}")
    _need(isinstance(spec.get("name"), str) and ID_RE.match(spec["name"] or ""), "'name' must be an identifier")
    hz = spec.get("physics_hz", 60)
    _need(isinstance(hz, int) and 10 <= hz <= 240, "'physics_hz' must be an int in 10..240")
    _need(isinstance(spec.get("seed", 0), int), "'seed' must be an int")
    _need(isinstance(spec.get("boot_ticks", 120), int) and spec.get("boot_ticks", 120) >= 1, "'boot_ticks' must be a positive int")
    ws = spec.get("window_size")
    _need(ws is None or (isinstance(ws, list) and len(ws) == 2 and all(isinstance(x, int) and 64 <= x <= 7680 for x in ws)),
          "'window_size' must be [width, height] ints")
    ms = spec.get("main_scene", "res://scenes/main.tscn")
    _need(isinstance(ms, str) and ms.startswith("res://") and ms.endswith((".tscn", ".scn")), "'main_scene' must be a res://*.tscn path")
    _need(isinstance(spec.get("game_args", []), list) and all(isinstance(a, str) for a in spec.get("game_args", [])), "'game_args' must be a list of strings")
    probes = spec.get("probes", {})
    _need(isinstance(probes, dict) and probes, "'probes' must be a non-empty object")
    for k, p in probes.items():
        _need(ID_RE.match(k) is not None, f"probe name {k!r} must be an identifier")
        _need(isinstance(p, dict) and isinstance(p.get("node", "."), str) and isinstance(p.get("expr", ""), str), f"probe {k!r} needs node/expr strings")
        _need(isinstance(p.get("volatile", False), bool), f"probe {k!r}: 'volatile' must be true/false")
    sigs = spec.get("signals", [])
    _need(isinstance(sigs, list), "'signals' must be a list")
    for s in sigs:
        _need(isinstance(s, dict) and ID_RE.match(str(s.get("id", ""))) and s.get("signal"), "each signal needs id and signal")
    b = spec.get("bindings", {})
    _need(isinstance(b, dict) and all(isinstance(v, list) and all(isinstance(x, str) for x in v) for v in b.values()),
          "'bindings' must map action -> list of key names")
    _validate_ops(spec.get("setup", []), "setup")
    scs = spec.get("scenarios")
    _need(isinstance(scs, list) and scs, "'scenarios' must be a non-empty list")
    seen = set()
    for sc in scs:
        _need(isinstance(sc, dict), "each scenario must be an object")
        sid = sc.get("id")
        _need(isinstance(sid, str) and ID_RE.match(sid), f"scenario id {sid!r} must be an identifier")
        _need(sid not in seen, f"duplicate scenario id {sid!r}")
        seen.add(sid)
        w = f"scenario {sid}"
        _need(sc.get("control", "other") in CONTROLS, f"{w}: control must be one of {CONTROLS}")
        dur = sc.get("duration")
        _need(isinstance(dur, (int, float)) and not isinstance(dur, bool) and 0 < dur, f"{w}: 'duration' (seconds) must be > 0")
        _need(int(round(dur * hz)) <= MAX_TICKS, f"{w}: duration too long")
        _need(isinstance(sc.get("pre_ticks", 3), int) and sc.get("pre_ticks", 3) >= 0, f"{w}: pre_ticks must be an int >= 0")
        _validate_ops(sc.get("setup", []), f"{w} setup")
        _validate_ops(sc.get("teardown", []), f"{w} teardown")
        tl = sc.get("timeline", [])
        _need(isinstance(tl, list), f"{w}: timeline must be a list")
        for i, e in enumerate(tl):
            _need(isinstance(e, dict), f"{w} timeline[{i}] must be an object")
            _need(("t" in e) != ("tick" in e), f"{w} timeline[{i}]: give exactly one of 't' (seconds) or 'tick'")
            tv = e.get("t", e.get("tick"))
            _need(isinstance(tv, (int, float)) and not isinstance(tv, bool) and tv >= 0, f"{w} timeline[{i}]: time must be >= 0")
            if "repeat" in e:
                _need(isinstance(e["repeat"], int) and 1 <= e["repeat"] <= MAX_REPEAT, f"{w} timeline[{i}]: repeat must be 1..{MAX_REPEAT}")
                _need(("every" in e) or ("every_ticks" in e), f"{w} timeline[{i}]: repeat needs 'every' (s) or 'every_ticks'")
            _validate_op({k: v for k, v in e.items() if k not in ("t", "tick", "repeat", "every", "every_ticks")}, f"{w} timeline[{i}]")
        _need(isinstance(sc.get("metrics", {}), dict), f"{w}: metrics must be an object")
        for mn, m in sc.get("metrics", {}).items():
            _need(ID_RE.match(mn) is not None, f"{w}: metric name {mn!r} must be an identifier")
            _need(isinstance(m, dict) and "fn" in m, f"{w}: metric {mn} needs 'fn'")
        _need(isinstance(sc.get("asserts", []), list), f"{w}: asserts must be a list")
        for a in sc.get("asserts", []):
            _need(isinstance(a, dict) and "metric" in a and "op" in a, f"{w}: each assert needs metric and op")


def compile_script(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Return the tick-based form for the Godot driver (timeline sorted, repeats expanded)."""
    validate_script(spec)
    hz = int(spec.get("physics_hz", 60))
    out = copy.deepcopy(spec)
    out["physics_hz"] = hz
    out.setdefault("seed", 0)
    out.setdefault("boot_ticks", 120)
    for sc in out["scenarios"]:
        sc["duration_ticks"] = int(round(sc["duration"] * hz))
        sc.setdefault("pre_ticks", 3)
        events: List[Dict[str, Any]] = []
        for e in sc.get("timeline", []):
            base_tick = e["tick"] if "tick" in e else int(round(e["t"] * hz))
            step = e.get("every_ticks", 0) or int(round(e.get("every", 0) * hz))
            n = e.get("repeat", 1)
            op = {k: v for k, v in e.items() if k not in ("t", "tick", "repeat", "every", "every_ticks")}
            if n > 1 and step < 1:
                raise ScriptError(f"scenario {sc['id']}: 'every' rounds to 0 ticks")
            for r in range(n):
                events.append(dict(op, tick=int(base_tick + r * step)))
        events.sort(key=lambda x: x["tick"])      # stable: same-tick ops keep file order
        for ev in events:
            if ev["tick"] > sc["duration_ticks"]:
                raise ScriptError(f"scenario {sc['id']}: event at tick {ev['tick']} is after the end ({sc['duration_ticks']})")
        sc["timeline"] = events
        for k in ("metrics", "asserts", "description"):
            sc.pop(k, None)           # judging stays in Python; the driver does not need it
    out.pop("tolerances", None)
    return out


def tick_of(seconds: float, hz: int = 60) -> int:
    return int(round(seconds * hz))


def dumps(obj: Any) -> str:
    return json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n"
