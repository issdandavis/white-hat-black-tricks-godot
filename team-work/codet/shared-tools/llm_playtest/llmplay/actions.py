"""The action vocabulary the LLM may use, strict validation of its JSON decision, and malformed-output recovery.

Decision JSON (one object per turn)::

    {"action": "go_to", "args": {"target": "objective", "gait": "jog"},
     "thought": "short reasoning", "observation_note": "what I noticed",
     "bug_flag": null | {"severity": "minor|major|critical", "summary": "..."} | "text",
     "done": false}
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

SEVERITIES = ["info", "minor", "major", "critical"]
GAITS = ("walk", "jog", "sprint")
BUTTONS = ("jump", "sprint", "run", "interact", "punch", "board", "drop_board", "manual")
TRICKS = ("ollie", "manual", "push")

# What the LLM may be told it can do. reset / quit / profile / char are owned by the harness, never the model.
DEFAULT_ACTIONS = ["go_to", "interact", "talk", "choose", "wait", "low", "board_on", "board_off", "skate_trick", "sleep", "observe", "places"]
STUB_ACTIONS = ["attack", "parry", "dodge"]            # answer not_available until Dive combat exists
ALL_ACTIONS = DEFAULT_ACTIONS + STUB_ACTIONS

ACTION_HELP = {
    "go_to": 'go_to {"target": <object id | place id | "objective">, "gait": "walk"|"jog"|"sprint" (optional), "via": "bus" (optional)}',
    "interact": 'interact {"id": <object id from nearby/focus>}  (must be close; go_to it first)',
    "talk": 'talk {"id": <person id from nearby>}',
    "choose": 'choose {"index": <0-based menu option>}  (only while a menu is open)',
    "wait": 'wait {"minutes": 1..240} or {"seconds": 1..600}, optional "skip": true',
    "low": 'low {"move": [x,y], "look": [yaw_delta,pitch_delta], "buttons": {"sprint": true,...}, "frames": 1..600}; '
           'move y=-1 is forward; buttons: ' + ", ".join(BUTTONS),
    "board_on": "board_on {}", "board_off": "board_off {}",
    "skate_trick": 'skate_trick {"name": "ollie"|"manual"|"push"}',
    "sleep": "sleep {}  (only at the bed)", "observe": "observe {}  (no-op, just look again)", "places": "places {}  (list named places)",
    "attack": "attack {}", "parry": "parry {}", "dodge": "dodge {}",
}


class DecisionError(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


@dataclass
class Decision:
    action: str
    args: Dict[str, Any] = field(default_factory=dict)
    thought: str = ""
    note: str = ""
    bug: Optional[Dict[str, str]] = None
    done: bool = False
    goal_met: Optional[bool] = None
    dropped_args: List[str] = field(default_factory=list)
    fallback: bool = False
    fallback_reason: str = ""

    def key(self) -> str:
        return self.action + json.dumps(self.args, sort_keys=True, separators=(",", ":"))

    def request(self) -> Dict[str, Any]:
        r = {"action": self.action}
        r.update(self.args)
        return r


def fallback(reason: str) -> Decision:
    """Safe action when the model's output is unusable: a read-only observe."""
    return Decision("observe", {}, thought="(fallback)", fallback=True, fallback_reason=reason[:200])


# ------------------------------------------------------------------ extraction
_FENCE = re.compile(r"```(?:json|JSON)?\s*(.*?)```", re.S)


def extract_json(text: str) -> Any:
    """Parse a JSON object from raw model text: plain, fenced, or buried in prose (first balanced {...}). Raises DecisionError."""
    if not isinstance(text, str) or not text.strip():
        raise DecisionError("empty reply")
    s = text.strip()
    cands = [s]
    cands += [m.strip() for m in _FENCE.findall(s)]
    for c in cands:
        try:
            v = json.loads(c)
            if isinstance(v, dict):
                return v
        except ValueError:
            pass
    # balanced-brace scan that respects strings
    for start in [i for i, ch in enumerate(s) if ch == "{"][:20]:
        depth, in_str, esc = 0, False, False
        for j in range(start, len(s)):
            ch = s[j]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        v = json.loads(s[start:j + 1])
                        if isinstance(v, dict):
                            return v
                    except ValueError:
                        pass
                    break
    raise DecisionError("no JSON object found in the reply")


# ------------------------------------------------------------------ validation
def _num(v: Any, name: str, lo: float, hi: float) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v:
        raise DecisionError(f"{name} must be a number")
    if not lo <= float(v) <= hi:
        raise DecisionError(f"{name} must be within {lo:g}..{hi:g}")
    return float(v) if not float(v).is_integer() else int(v)


def _ident(v: Any, name: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise DecisionError(f"{name} must be a non-empty string")
    v = v.strip()
    if len(v) > 80 or "\n" in v:
        raise DecisionError(f"{name} is too long or multi-line")
    return v


def _pair(v: Any, name: str, lo: float, hi: float) -> List[float]:
    if not isinstance(v, (list, tuple)) or len(v) != 2:
        raise DecisionError(f"{name} must be a [x, y] pair")
    return [_num(v[0], name + "[0]", lo, hi), _num(v[1], name + "[1]", lo, hi)]


def validate_args(action: str, raw: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Return (clean args, dropped keys). Raises DecisionError."""
    a = dict(raw)
    out: Dict[str, Any] = {}
    if action == "go_to":
        t = a.pop("target", a.pop("id", a.pop("place", None)))
        out["target"] = _ident(t, "target")
        if a.get("gait") is not None:
            if a["gait"] not in GAITS:
                raise DecisionError("gait must be walk, jog or sprint")
            out["gait"] = a.pop("gait")
        if a.get("via") is not None:
            if a["via"] != "bus":
                raise DecisionError('via must be "bus"')
            out["via"] = a.pop("via")
    elif action in ("interact", "talk"):
        out["id"] = _ident(a.pop("id", a.pop("target", None)), "id")
    elif action == "choose":
        i = a.pop("index", None)
        if isinstance(i, bool) or not isinstance(i, int) or i < 0 or i > 50:
            raise DecisionError("index must be an integer 0..50")
        out["index"] = i
    elif action == "wait":
        has_m, has_s = a.get("minutes") is not None, a.get("seconds") is not None
        if has_m == has_s:
            raise DecisionError("wait needs exactly one of minutes or seconds")
        if has_m:
            out["minutes"] = _num(a.pop("minutes"), "minutes", 0.1, 240)
        else:
            out["seconds"] = _num(a.pop("seconds"), "seconds", 0.1, 600)
        if a.get("skip") is not None:
            if not isinstance(a["skip"], bool):
                raise DecisionError("skip must be true/false")
            out["skip"] = a.pop("skip")
    elif action == "low":
        if all(a.get(k) is None for k in ("move", "look", "buttons")):
            raise DecisionError("low needs move, look or buttons")
        if a.get("move") is not None:
            out["move"] = _pair(a.pop("move"), "move", -1, 1)
        if a.get("look") is not None:
            out["look"] = _pair(a.pop("look"), "look", -3.2, 3.2)
        if a.get("buttons") is not None:
            b = a.pop("buttons")
            if not isinstance(b, dict) or not b:
                raise DecisionError("buttons must be an object like {\"sprint\": true}")
            for k, v in b.items():
                if k not in BUTTONS:
                    raise DecisionError(f"unknown button {k!r}")
                if not isinstance(v, bool):
                    raise DecisionError(f"button {k} must be true/false")
            out["buttons"] = dict(b)
        f = a.pop("frames", 6)
        if isinstance(f, bool) or not isinstance(f, int) or not 1 <= f <= 600:
            raise DecisionError("frames must be an integer 1..600")
        out["frames"] = f
    elif action == "skate_trick":
        n = a.pop("name", None)
        if n not in TRICKS:
            raise DecisionError("name must be ollie, manual or push")
        out["name"] = n
    # everything else takes no arguments
    return out, sorted(a.keys())


def _bug(v: Any) -> Optional[Dict[str, str]]:
    if v in (None, False, "", {}, "none", "None", "null"):
        return None
    if v is True:
        return {"severity": "major", "summary": "(model flagged a bug without details)"}
    if isinstance(v, str):
        return {"severity": "major", "summary": v.strip()[:300]}
    if isinstance(v, dict):
        sev = str(v.get("severity", "major")).lower()
        sev = sev if sev in SEVERITIES else "major"
        summ = str(v.get("summary") or v.get("description") or v.get("text") or "").strip()[:300]
        return {"severity": sev, "summary": summ or "(no summary)"}
    return None


def parse_decision(text: str, allowed: Optional[List[str]] = None) -> Decision:
    """Strictly validate the model's reply. Raises DecisionError with a short reason the model can be shown."""
    allowed = list(allowed or DEFAULT_ACTIONS)
    d = extract_json(text)
    act = d.get("action")
    if not isinstance(act, str):
        raise DecisionError("'action' must be a string")
    act = act.strip()
    if act in ("reset", "quit", "profile", "char", "hello"):
        raise DecisionError(f"action {act!r} is reserved for the test harness")
    if act not in allowed:
        raise DecisionError(f"unknown action {act!r}; use one of: {', '.join(allowed)}")
    raw_args = d.get("args", None)
    if raw_args is None:                       # accept flat form: {"action":"go_to","target":"x"}
        reserved = {"action", "thought", "observation_note", "note", "bug_flag", "done", "goal_met", "args"}
        raw_args = {k: v for k, v in d.items() if k not in reserved}
    if not isinstance(raw_args, dict):
        raise DecisionError("'args' must be an object")
    args, dropped = validate_args(act, raw_args)
    done = d.get("done", False)
    if not isinstance(done, bool):
        done = str(done).lower() in ("true", "yes", "1")
    gm = d.get("goal_met")
    return Decision(act, args, thought=str(d.get("thought", ""))[:600], note=str(d.get("observation_note", d.get("note", "")))[:600],
                    bug=_bug(d.get("bug_flag")), done=done, goal_met=gm if isinstance(gm, bool) else None, dropped_args=dropped)
