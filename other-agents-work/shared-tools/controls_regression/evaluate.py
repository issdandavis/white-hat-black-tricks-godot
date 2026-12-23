"""Turn a Godot trace into measured metrics, pass/fail checks and baseline drift.

Pure stdlib. Input: the original script spec + the ``controls-trace/1`` JSON the driver wrote.
License: MIT (original work).
"""
from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Optional, Tuple

COMP = {"x": 0, "y": 1, "z": 2}


class EvalError(ValueError):
    """A metric or assert in the script is malformed (exit 2)."""


# --------------------------------------------------------------------------- series helpers
def window(samples: List[dict], t0: Optional[float], t1: Optional[float]) -> List[dict]:
    lo = -math.inf if t0 is None else t0 - 1e-9
    hi = math.inf if t1 is None else t1 + 1e-9
    return [s for s in samples if lo <= s["t"] <= hi]


def _comp_value(v: Any, comp: Any) -> Optional[float]:
    if v is None:
        return None
    if comp is None:
        if isinstance(v, bool):
            return 1.0 if v else 0.0
        if isinstance(v, (int, float)):
            return float(v)
        return None
    idx = COMP[comp] if isinstance(comp, str) else int(comp)
    if isinstance(v, (list, tuple)) and idx < len(v):
        return float(v[idx])
    return None


def series(samples: List[dict], probe: str, comp: Any = None) -> List[Tuple[float, float]]:
    out = []
    for s in samples:
        if probe not in s:
            raise EvalError(f"probe {probe!r} is not in the trace")
        x = _comp_value(s[probe], comp)
        if x is not None:
            out.append((s["t"], x))
    return out


def hspeed(v: Any) -> Optional[float]:
    if isinstance(v, (list, tuple)) and len(v) >= 3:
        return math.hypot(v[0], v[2])
    return None


def hseries(samples: List[dict], probe: str) -> List[Tuple[float, float]]:
    return [(s["t"], hspeed(s[probe])) for s in samples if probe in s and hspeed(s[probe]) is not None]


def _need_data(vals: list, what: str):
    if not vals:
        raise EvalError(f"{what}: no data in the window (is the probe null, or the window outside the scenario?)")


# --------------------------------------------------------------------------- metric functions
# Each takes (ctx, params) where ctx = {"samples": [...], "signals": [...], "hz": int}; returns a scalar.
def m_max_hspeed(ctx, p):
    v = [x for _, x in hseries(window(ctx["samples"], p.get("t0"), p.get("t1")), p.get("probe", "vel"))]
    _need_data(v, "max_hspeed")
    return max(v)


def m_mean_hspeed(ctx, p):
    v = [x for _, x in hseries(window(ctx["samples"], p.get("t0"), p.get("t1")), p.get("probe", "vel"))]
    _need_data(v, "mean_hspeed")
    return sum(v) / len(v)


def m_final_hspeed(ctx, p):
    v = hseries(ctx["samples"], p.get("probe", "vel"))
    _need_data(v, "final_hspeed")
    return v[-1][1]


def m_time_to_hspeed(ctx, p):
    """First time (s) horizontal speed >= p['value']; -1 if it never gets there."""
    for t, x in hseries(window(ctx["samples"], p.get("t0"), p.get("t1")), p.get("probe", "vel")):
        if x >= p["value"]:
            return t
    return -1.0


def _hdisp(ctx, p):
    w = window(ctx["samples"], p.get("t0"), p.get("t1"))
    pts = [s[p.get("probe", "pos")] for s in w if isinstance(s.get(p.get("probe", "pos")), list)]
    _need_data(pts, "displacement")
    return pts[-1][0] - pts[0][0], pts[-1][2] - pts[0][2]


def m_distance(ctx, p):
    dx, dz = _hdisp(ctx, p)
    return math.hypot(dx, dz)


def m_heading_dot(ctx, p):
    """Cosine between horizontal displacement and p['dir'] = [x, z]. 1.0 = exactly that way."""
    dx, dz = _hdisp(ctx, p)
    n = math.hypot(dx, dz)
    dn = math.hypot(*p["dir"])
    if n < 1e-9 or dn < 1e-9:
        return 0.0
    return (dx * p["dir"][0] + dz * p["dir"][1]) / (n * dn)


def m_lateral_drift(ctx, p):
    """Largest sideways distance from the straight line along p['dir'] = [x, z] through the start."""
    w = window(ctx["samples"], p.get("t0"), p.get("t1"))
    pts = [s[p.get("probe", "pos")] for s in w if isinstance(s.get(p.get("probe", "pos")), list)]
    _need_data(pts, "lateral_drift")
    dn = math.hypot(*p["dir"])
    ux, uz = p["dir"][0] / dn, p["dir"][1] / dn
    return max(abs((q[0] - pts[0][0]) * uz - (q[2] - pts[0][2]) * ux) for q in pts)


def _agg(name: str, fn: Callable[[List[float]], float]):
    def f(ctx, p):
        v = [x for _, x in series(window(ctx["samples"], p.get("t0"), p.get("t1")), p["probe"], p.get("comp"))]
        _need_data(v, name)
        return fn(v)
    return f


m_min = _agg("min", min)
m_max = _agg("max", max)
m_mean = _agg("mean", lambda v: sum(v) / len(v))
m_first = _agg("first", lambda v: v[0])
m_last = _agg("last", lambda v: v[-1])
m_delta = _agg("delta", lambda v: v[-1] - v[0])
m_max_abs_step = _agg("max_abs_step", lambda v: max([abs(b - a) for a, b in zip(v, v[1:])] or [0.0]))


def m_any_true(ctx, p):
    v = [x for _, x in series(window(ctx["samples"], p.get("t0"), p.get("t1")), p["probe"], p.get("comp"))]
    return 1.0 if any(x >= 0.5 for x in v) else 0.0


def m_first_true_time(ctx, p):
    for t, x in series(window(ctx["samples"], p.get("t0"), p.get("t1")), p["probe"], p.get("comp")):
        if x >= 0.5:
            return t
    return -1.0


def m_final_string(ctx, p):
    for s in reversed(window(ctx["samples"], p.get("t0"), p.get("t1"))):
        if p["probe"] in s:
            return str(s[p["probe"]])
    raise EvalError(f"final_string: probe {p['probe']!r} not in trace")


def m_any_string(ctx, p):
    """1.0 if any sample's string contains p['contains'] (case-insensitive), else 0.0."""
    needle = str(p["contains"]).lower()
    for s in window(ctx["samples"], p.get("t0"), p.get("t1")):
        if needle in str(s.get(p["probe"], "")).lower():
            return 1.0
    return 0.0


def m_signal_count(ctx, p):
    return float(sum(1 for e in ctx["signals"] if e["id"] == p["id"]))


def m_follow_distance(ctx, p):
    """Mean 3D distance from the follow target (p['target']) to the camera probe (p['cam'])."""
    d = []
    for s in window(ctx["samples"], p.get("t0"), p.get("t1")):
        a, b = s.get(p.get("target", "pos")), s.get(p.get("cam", "cam"))
        if isinstance(a, list) and isinstance(b, list):
            d.append(math.dist(a, b))
    _need_data(d, "follow_distance")
    return sum(d) / len(d)


def m_follow_alignment(ctx, p):
    """Mean cosine between (camera - target) on the ground plane and 'behind the yaw' = (sin yaw, cos yaw).
    1.0 = the camera sits exactly behind the player for that yaw (Godot's Basis(UP, yaw) * +Z)."""
    cs = []
    for s in window(ctx["samples"], p.get("t0"), p.get("t1")):
        a, b, yaw = s.get(p.get("target", "pos")), s.get(p.get("cam", "cam")), s.get(p.get("yaw", "yaw"))
        if isinstance(a, list) and isinstance(b, list) and isinstance(yaw, (int, float)):
            ox, oz = b[0] - a[0], b[2] - a[2]
            n = math.hypot(ox, oz)
            if n > 1e-6:
                cs.append((ox * math.sin(yaw) + oz * math.cos(yaw)) / n)
    _need_data(cs, "follow_alignment")
    return sum(cs) / len(cs)


def m_const(ctx, p):
    return float(p["value"])


METRICS: Dict[str, Callable[[dict, dict], Any]] = {
    "max_hspeed": m_max_hspeed, "mean_hspeed": m_mean_hspeed, "final_hspeed": m_final_hspeed,
    "time_to_hspeed": m_time_to_hspeed, "distance": m_distance, "heading_dot": m_heading_dot,
    "lateral_drift": m_lateral_drift, "min": m_min, "max": m_max, "mean": m_mean, "first": m_first,
    "last": m_last, "delta": m_delta, "max_abs_step": m_max_abs_step, "any_true": m_any_true,
    "first_true_time": m_first_true_time, "final_string": m_final_string, "any_string": m_any_string,
    "signal_count": m_signal_count, "follow_distance": m_follow_distance,
    "follow_alignment": m_follow_alignment, "const": m_const,
}


def compute_metrics(scenario_spec: dict, scen_trace: dict, hz: int) -> Dict[str, Any]:
    ctx = {"samples": scen_trace["samples"], "signals": scen_trace.get("signals", []), "hz": hz}
    out: Dict[str, Any] = {}
    for name, m in scenario_spec.get("metrics", {}).items():
        fn = METRICS.get(m["fn"])
        if fn is None:
            raise EvalError(f"metric {name}: unknown fn {m['fn']!r} (known: {', '.join(sorted(METRICS))})")
        try:
            out[name] = fn(ctx, m)
        except EvalError as e:
            raise EvalError(f"scenario {scenario_spec.get('id', '?')}, metric {name} ({m['fn']}): {e}") from e
        except KeyError as e:
            raise EvalError(f"metric {name} ({m['fn']}) is missing parameter {e}") from e
    return out


# --------------------------------------------------------------------------- asserts
OPS = ("eq", "ne", "approx", "rel", "gt", "ge", "lt", "le", "between", "true", "false", "contains")


def _resolve(val: Any, local: Dict[str, Any], allm: Dict[str, Any]) -> Any:
    if isinstance(val, dict) and "ref" in val:
        ref = val["ref"]
        got = local.get(ref, allm.get(ref))
        if got is None or isinstance(got, str):
            raise EvalError(f"ref {ref!r} is not a numeric metric (known: {', '.join(sorted(allm))})")
        return got * val.get("mul", 1.0) + val.get("add", 0.0)
    return val


def check_assert(a: dict, local: Dict[str, Any], allm: Dict[str, Any]) -> dict:
    """Evaluate one assert dict against measured metrics. Returns a result record."""
    name = a["metric"]
    op = a["op"]
    if op not in OPS:
        raise EvalError(f"unknown assert op {op!r} (known: {', '.join(OPS)})")
    if name not in local:
        raise EvalError(f"assert refers to unknown metric {name!r} (known: {', '.join(sorted(local))})")
    got = local[name]
    exp = _resolve(a.get("value"), local, allm)
    tol = a.get("tol")
    ok: bool
    if op == "true":
        ok = bool(got) and got != 0
    elif op == "false":
        ok = (not got) or got == 0
    elif op == "contains":
        ok = str(exp).lower() in str(got).lower()
    elif op == "eq":
        ok = got == exp
    elif op == "ne":
        ok = got != exp
    elif op == "between":
        lo, hi = (_resolve(x, local, allm) for x in a["value"])
        exp = [lo, hi]
        ok = lo <= got <= hi
    else:
        if tol is None and op in ("approx", "rel"):
            raise EvalError(f"assert {name}: op '{op}' needs 'tol'")
        if op == "approx":
            ok = abs(got - exp) <= tol
        elif op == "rel":
            ok = abs(got - exp) <= tol * abs(exp)
        elif op == "gt":
            ok = got > exp
        elif op == "ge":
            ok = got >= exp
        elif op == "lt":
            ok = got < exp
        else:
            ok = got <= exp
    return {"metric": name, "op": op, "expected": exp, "tol": tol, "measured": got,
            "status": "pass" if ok else "fail", "why": a.get("why", "")}


# --------------------------------------------------------------------------- baseline
DEFAULT_TRACK = {"abs": 0.05, "rel": 0.03}


def track_spec(metric_def: dict) -> Optional[dict]:
    t = metric_def.get("track")
    if t in (None, False):
        return None
    if t is True:
        return dict(DEFAULT_TRACK)
    if isinstance(t, dict):
        return {"abs": float(t.get("abs", DEFAULT_TRACK["abs"])), "rel": float(t.get("rel", DEFAULT_TRACK["rel"]))}
    raise EvalError(f"'track' must be true or an object with abs/rel (got {t!r})")


def compare_baseline(key: str, got: float, base: Optional[float], tr: dict) -> dict:
    if base is None:
        return {"metric": key, "status": "no_baseline", "measured": got, "baseline": None, "allowed": None}
    allowed = max(tr["abs"], tr["rel"] * abs(base))
    status = "pass" if abs(got - base) <= allowed else "drift"
    return {"metric": key, "status": status, "measured": got, "baseline": base, "allowed": allowed,
            "delta": got - base}


# --------------------------------------------------------------------------- bindings
def check_bindings(expected: Dict[str, List[str]], seen: Dict[str, dict]) -> List[dict]:
    out = []
    for action, keys in expected.items():
        s = seen.get(action)
        if not s or not s.get("exists"):
            out.append({"action": action, "status": "fail", "why": "action missing from the InputMap", "expected": keys, "events": []})
            continue
        missing = [k for k in keys if k not in s.get("events", [])]
        out.append({"action": action, "status": "fail" if missing else "pass", "expected": keys,
                    "events": s.get("events", []), "why": f"missing {missing}" if missing else ""})
    return out
