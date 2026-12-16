"""Anomaly detectors over the step trace: stuck, action-repeat loop, error streak; plus coverage metrics.

Detectors are pure functions of the trace so they are unit-testable without a game or a model.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

# bridge error codes that are the player's (or model's) mistake, i.e. correct game behaviour, not a bug
EXPECTED_CODES = {"bad_args", "bad_request", "unknown_target", "unknown_id", "unknown_action", "too_far", "not_in_focus", "not_a_person",
                  "bad_index", "no_menu", "not_available", "not_here", "no_board", "not_riding", "clock_off", "not_at_bed", "in_room",
                  "not_in_room", "no_objective", "busy", "cooldown", "timeout", "last_bus_gone", "not_ready",
                  "not_nearby", "no_character"}   # not_nearby: SimAgentBridge adapter; no_character: char op not used by the playtester
MOVE_ACTIONS = {"go_to", "low"}


@dataclass
class Step:
    n: int
    action: str
    args: Dict[str, Any]
    ok: bool
    error_code: str = ""
    pos: Optional[Tuple[float, float]] = None        # (x, z)
    sig: str = ""                                    # progress signature (no clock/step counters)
    movement: bool = False                           # the action tried to move Jules
    place: str = ""
    error_msg: str = ""

    def key(self) -> str:
        return self.action + json.dumps(self.args, sort_keys=True, separators=(",", ":"))


def movement_intent(action: str, args: Dict[str, Any]) -> bool:
    if action == "go_to":
        return True
    if action == "low":
        mv = args.get("move")
        return bool(mv) and any(abs(float(c)) > 0.05 for c in mv)
    return False


def obs_position(obs: Dict[str, Any]) -> Optional[Tuple[float, float]]:
    p = ((obs or {}).get("jules") or {}).get("pos")
    if isinstance(p, (list, tuple)) and len(p) >= 3 and all(isinstance(c, (int, float)) for c in p[:3]):
        return (float(p[0]), float(p[2]))
    return None


def obs_signature(obs: Dict[str, Any]) -> str:
    """What counts as 'something changed': position (25 cm), place, dialogue, menu, objective step, focus, money, done."""
    if not isinstance(obs, dict):
        return ""
    pos = obs_position(obs)
    q = None if pos is None else (round(pos[0] * 4) / 4, round(pos[1] * 4) / 4)
    ob = obs.get("objective") or {}
    d = obs.get("dialogue") or {}
    m = obs.get("menu") or {}
    f = obs.get("focus") or {}
    sig = [q, obs.get("place"), d.get("line") if isinstance(d, dict) else d, m.get("title") if isinstance(m, dict) else m,
           ob.get("step") if isinstance(ob, dict) else None, f.get("id") if isinstance(f, dict) else None,
           obs.get("money"), obs.get("credits"), obs.get("done")]
    return json.dumps(sig, sort_keys=True, default=str)


@dataclass
class Finding:
    kind: str
    detail: str
    severity: str = "major"


def detect_stuck(steps: Sequence[Step], window: int = 6, eps: float = 0.5) -> Optional[Finding]:
    """Stuck = the last ``window`` steps all tried to move, yet every position stayed within ``eps`` metres of the first."""
    if window < 2 or len(steps) < window:
        return None
    tail = list(steps[-window:])
    if not all(s.movement for s in tail) or any(s.pos is None for s in tail):
        return None
    x0, z0 = tail[0].pos        # type: ignore[misc]
    far = max(math.hypot(s.pos[0] - x0, s.pos[1] - z0) for s in tail)      # type: ignore[index]
    if far <= eps:
        return Finding("stuck", f"{window} movement actions in a row moved Jules only {far:.2f} m (limit {eps} m) "
                                f"around ({x0:.1f}, {z0:.1f}) in '{tail[-1].place}'", "critical")
    return None


def detect_action_loop(steps: Sequence[Step], repeat: int = 4, cycles: int = 3) -> Optional[Finding]:
    """Same action+args ``repeat`` times in a row, or an A,B(,C) cycle ``cycles`` times, with no change in the progress signature."""
    n = len(steps)
    slow = {"wait", "observe", "places"}
    if n >= repeat:
        last = steps[-1]
        need = repeat * 2 if last.action in slow else repeat
        if n >= need:
            tail = steps[-need:]
            if all(s.key() == last.key() for s in tail) and len({s.sig for s in tail}) == 1:
                return Finding("action_loop", f"'{last.action}' with the same arguments {need} times in a row and nothing changed", "major")
    for p in (2, 3):
        span = p * cycles
        if n >= span:
            tail = steps[-span:]
            keys = [s.key() for s in tail]
            if len(set(keys[:p])) >= 2 and all(keys[i] == keys[i % p] for i in range(span)) and len({s.sig for s in tail}) <= p:
                return Finding("action_loop", f"a cycle of {p} actions ({', '.join(s.action for s in tail[:p])}) repeated {cycles} times with no progress", "major")
    return None


def detect_error_streak(steps: Sequence[Step], limit: int = 5) -> Optional[Finding]:
    if len(steps) >= limit and all(not s.ok for s in steps[-limit:]):
        codes = Counter(s.error_code for s in steps[-limit:])
        # a streak of "busy"/"timeout" means the game itself is not accepting input (possible soft-lock); other refusals are usually the model's mistakes
        # ...unless every refusal tells the player how to proceed ("use wait or observe", "use choose {index}"): then it is the model ignoring advice
        advised = all(re.search(r"\buse (wait|choose|observe)\b|choose \{", s.error_msg) for s in steps[-limit:])
        sev = "major" if set(codes) <= {"busy", "timeout"} and not advised else "minor"
        return Finding("error_streak", f"the last {limit} bridge calls all failed ({dict(codes)})", sev)
    return None


class Escalator:
    """First detection of a condition = a recoverable warning (the model is told); if it persists ``patience`` more steps it
    becomes a failure and the run stops. If the condition clears, the warning is kept as 'recovered'."""

    def __init__(self, patience: int = 3):
        self.patience = patience
        self.active: Dict[str, int] = {}
        self.records: Dict[str, Dict[str, Any]] = {}

    def update(self, step_n: int, findings: Sequence[Finding]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Returns (new_warnings, escalations) for this step."""
        new, esc = [], []
        now = {f.kind: f for f in findings}
        for kind in list(self.active):
            if kind not in now:
                self.active.pop(kind)
                self.records[kind]["recovered"] = True
                self.records[kind]["recovered_at_step"] = step_n
        for kind, f in now.items():
            if kind not in self.active:
                self.active[kind] = 0
                rec = {"kind": kind, "severity": "minor", "detail": f.detail, "step": step_n, "recovered": False, "escalated": False,
                       "base_severity": f.severity}
                self.records[kind + "@" + str(step_n)] = rec
                self.records[kind] = rec
                new.append(rec)
            else:
                self.active[kind] += 1
                rec = self.records[kind]
                if self.active[kind] >= self.patience and not rec["escalated"]:
                    rec.update(escalated=True, severity=f.severity, detail=f.detail + f" (persisted {self.active[kind]} more steps)", escalated_at_step=step_n)
                    esc.append(rec)
        return new, esc

    def all_records(self) -> List[Dict[str, Any]]:
        seen, out = set(), []
        for k, r in self.records.items():
            if id(r) not in seen:
                seen.add(id(r))
                out.append(r)
        return sorted(out, key=lambda r: r["step"])


@dataclass
class Coverage:
    places: Set[str] = field(default_factory=set)
    areas: Set[str] = field(default_factory=set)
    seen_ids: Set[str] = field(default_factory=set)
    interacted: Set[str] = field(default_factory=set)
    talked: Set[str] = field(default_factory=set)
    menus: Set[str] = field(default_factory=set)
    speakers: Set[str] = field(default_factory=set)
    actions: Counter = field(default_factory=Counter)
    errors: Counter = field(default_factory=Counter)
    distance_m: float = 0.0
    _last: Optional[Tuple[float, float]] = None
    bbox: List[float] = field(default_factory=lambda: [math.inf, math.inf, -math.inf, -math.inf])

    def observe(self, obs: Dict[str, Any]) -> None:
        if not isinstance(obs, dict):
            return
        if obs.get("place"):
            self.places.add(str(obs["place"]))
        if obs.get("area"):
            self.areas.add(str(obs["area"]))
        for n in obs.get("nearby") or []:
            if isinstance(n, dict) and n.get("id"):
                self.seen_ids.add(str(n["id"]))
        if isinstance(obs.get("menu"), dict) and obs["menu"].get("title"):
            self.menus.add(str(obs["menu"]["title"]))
        if isinstance(obs.get("dialogue"), dict) and obs["dialogue"].get("speaker"):
            self.speakers.add(str(obs["dialogue"]["speaker"]))
        p = obs_position(obs)
        if p:
            if self._last is not None:
                d = math.hypot(p[0] - self._last[0], p[1] - self._last[1])
                if d < 200:                 # ignore teleports (scene changes)
                    self.distance_m += d
            self._last = p
            self.bbox = [min(self.bbox[0], p[0]), min(self.bbox[1], p[1]), max(self.bbox[2], p[0]), max(self.bbox[3], p[1])]

    def record_action(self, action: str, args: Dict[str, Any], ok: bool, code: str) -> None:
        self.actions[action] += 1
        if not ok:
            self.errors[code or "unknown"] += 1
        elif action == "interact":
            self.interacted.add(str(args.get("id")))
        elif action == "talk":
            self.talked.add(str(args.get("id")))

    def summary(self) -> Dict[str, Any]:
        bb = None if self.bbox[0] == math.inf else [round(x, 1) for x in self.bbox]
        return {"places_visited": sorted(self.places), "areas_visited": sorted(self.areas), "n_places": len(self.places),
                "interactables_seen": len(self.seen_ids), "interacted": sorted(self.interacted), "talked_to": sorted(self.talked),
                "menus_seen": sorted(self.menus), "speakers": sorted(self.speakers), "actions_used": dict(self.actions),
                "bridge_errors_by_code": dict(self.errors), "distance_m": round(self.distance_m, 1), "bounds_xz": bb}


def goal_success(goal: Dict[str, Any], cov: Coverage, obs: Dict[str, Any], steps_done: int) -> Optional[bool]:
    """True/False if the goal declares machine-checkable success conditions, None if it has none."""
    s = goal.get("success") or {}
    if not s:
        return None
    ok = True
    if s.get("obs_done"):
        ok &= bool((obs or {}).get("done"))
    ok &= len(cov.places) >= int(s.get("min_places", 0))
    ok &= len(cov.interacted) >= int(s.get("min_interactions", 0))
    ok &= len(cov.talked) >= int(s.get("min_talks", 0))
    ok &= steps_done >= int(s.get("min_steps", 0))
    return ok
