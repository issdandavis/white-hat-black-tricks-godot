"""Goals/personas, the system prompt, observation summarising and message building (state-only and vision)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from . import PROTOCOL
from .actions import ACTION_HELP, DEFAULT_ACTIONS, STUB_ACTIONS

GOALS_DIR = Path(__file__).resolve().parent.parent / "goals"
OBS_MARK = "OBS_JSON="
PLACES_MARK = "PLACES_JSON="


class GoalError(Exception):
    pass


def validate_goal(g: Any) -> Dict[str, Any]:
    if not isinstance(g, dict):
        raise GoalError("goal must be a JSON object")
    for k in ("id", "goal"):
        if not isinstance(g.get(k), str) or not g[k].strip():
            raise GoalError(f"goal needs a non-empty string '{k}'")
    out = dict(g)
    out.setdefault("title", out["id"])
    out.setdefault("persona", "A careful, curious play-tester.")
    out.setdefault("tips", [])
    ms = out.get("max_steps", 30)
    if isinstance(ms, bool) or not isinstance(ms, int) or not 1 <= ms <= 1000:
        raise GoalError("max_steps must be an integer 1..1000")
    out["max_steps"] = ms
    acts = out.get("allowed_actions")
    if acts is not None:
        if not isinstance(acts, list) or not acts or any(a not in ACTION_HELP for a in acts):
            raise GoalError("allowed_actions must be a list of known actions: " + ", ".join(ACTION_HELP))
    succ = out.get("success", {})
    if not isinstance(succ, dict):
        raise GoalError("success must be an object")
    for k, v in succ.items():
        if k not in ("obs_done", "min_places", "min_interactions", "min_talks", "min_steps"):
            raise GoalError(f"unknown success condition {k!r}")
        if k == "obs_done" and not isinstance(v, bool):
            raise GoalError("success.obs_done must be true/false")
        if k != "obs_done" and (isinstance(v, bool) or not isinstance(v, int) or v < 0):
            raise GoalError(f"success.{k} must be a non-negative integer")
    out["success"] = succ
    return out


def list_goals() -> List[str]:
    return sorted(p.stem for p in GOALS_DIR.glob("*.json"))


def load_goal(name_or_path: Optional[str] = None, text: Optional[str] = None) -> Dict[str, Any]:
    if text:
        return validate_goal({"id": "custom", "title": "Custom goal", "goal": text})
    name = name_or_path or "explore_room"
    p = Path(name)
    if not p.is_file():
        p = GOALS_DIR / (name if name.endswith(".json") else name + ".json")
    if not p.is_file():
        raise GoalError(f"unknown goal {name!r}; built-ins: {', '.join(list_goals())} (or pass a JSON file / --goal TEXT)")
    try:
        return validate_goal(json.loads(p.read_text(encoding="utf-8")))
    except ValueError as e:
        raise GoalError(f"{p}: invalid JSON: {e}")


def system_prompt(goal: Dict[str, Any], places: Sequence[Dict[str, Any]], allowed: Sequence[str], vision: bool, max_steps: int) -> str:
    acts = "\n".join("  - " + ACTION_HELP[a] for a in allowed)
    pl = [{"id": p.get("id"), "name": p.get("name")} for p in list(places)[:60]]
    stub_note = ""
    if any(a in allowed for a in STUB_ACTIONS):
        stub_note = "attack/parry/dodge are not built yet and answer not_available (that is expected, not a bug).\n"
    vis = ("Each turn may include a screenshot of the game. Use it to spot visual problems (clipping, missing textures, "
           "unreadable text, odd camera) and report them with bug_flag.\n") if vision else ""
    return f"""You are an automated play-tester for the video game "White Hat, Black Tricks" (a college RPG, PG rated), controlling the player character Jules through the {PROTOCOL} AgentBridge.
Persona: {goal['persona']}
Your goal: {goal['goal']}
You have at most {max_steps} steps. Every turn you receive the game's observation as one line "{OBS_MARK}{{...}}" and must answer with EXACTLY ONE JSON object and nothing else:
{{"action": "<name>", "args": {{...}}, "thought": "<one short sentence>", "observation_note": "<what you noticed, or empty>", "bug_flag": null, "done": false}}
Allowed actions (args in braces):
{acts}
Rules:
- Use ids exactly as they appear in obs.nearby[].id, obs.focus.id, obs.objective.target_id or the places list. Do not invent ids unless your persona says to probe invalid input on purpose.
- If obs.menu is not null you must answer it with choose before anything else works. If obs.dialogue is showing, interact/choose to advance.
- bug_flag: set to {{"severity": "minor|major|critical", "summary": "..."}} ONLY for real problems: stuck in geometry, walking through walls, wrong/contradictory text, soft-locks, crashes, unreachable objectives, visual glitches. Normal refusals such as too_far, not_available or bad_args that you caused are NOT bugs.
- If last_result.ok is false read the error code/message and adapt; do not repeat a failing action more than twice.
- Set "done": true when the goal is complete, or when you cannot make further progress (then explain in observation_note).
{stub_note}{vis}Known places (ids): {PLACES_MARK}{json.dumps(pl, separators=(',', ':'), ensure_ascii=False)}
{('Tips: ' + ' '.join(goal['tips'])) if goal.get('tips') else ''}""".strip()


def _r(v: Any, n: int = 2) -> Any:
    return round(v, n) if isinstance(v, float) else v


def summarize_obs(obs: Dict[str, Any], *, max_nearby: int = 8, max_events: int = 6) -> Dict[str, Any]:
    """Compact, token-cheap view of one wbt-agent/1 observation (schema_version 1)."""
    if not isinstance(obs, dict):
        return {}
    j = obs.get("jules") or {}
    o: Dict[str, Any] = {"clock": obs.get("clock"), "day": obs.get("day"), "place": obs.get("place"), "area": obs.get("area"),
                         "pos": [_r(x) for x in (j.get("pos") or [])], "yaw": _r(j.get("yaw")), "gait": j.get("gait"),
                         "board": j.get("board"), "seated": j.get("seated"), "holding": j.get("holding")}
    ob = obs.get("objective")
    if isinstance(ob, dict):
        o["objective"] = {k: ob.get(k) for k in ("title", "step", "target_id", "target_dist") if ob.get(k) is not None}
        if ob.get("lines"):
            o["objective"]["lines"] = [str(x)[:140] for x in ob["lines"][:3]]
    if obs.get("focus"):
        o["focus"] = obs["focus"]
    near = []
    for n in (obs.get("nearby") or [])[:max_nearby]:
        if isinstance(n, dict):
            near.append({"id": n.get("id"), "name": n.get("name"), "kind": n.get("kind"), "d": _r(n.get("distance")),
                         "bearing": _r(n.get("bearing_deg"), 0), "verbs": n.get("verbs")})
    o["nearby"] = near
    for k in ("dialogue", "menu", "toast"):
        if obs.get(k):
            o[k] = obs[k]
    ev = obs.get("events") or []
    if ev:
        o["events"] = ev[-max_events:]
    for k in ("money", "credits", "done"):
        if obs.get(k) not in (None, 0, False):
            o[k] = obs[k]
    if obs.get("last_bus"):
        o["last_bus"] = obs["last_bus"]
    return {k: v for k, v in o.items() if v not in (None, [], {})}


def result_summary(reply: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not reply:
        return None
    r: Dict[str, Any] = {"ok": bool(reply.get("ok"))}
    if reply.get("ok"):
        res = reply.get("result")
        if res:
            r["result"] = json.loads(json.dumps(res, default=str))
    else:
        e = reply.get("error") or {}
        r["error"] = {"code": e.get("code"), "message": str(e.get("message", ""))[:200]}
    if reply.get("sim_s") is not None:
        r["sim_s"] = reply["sim_s"]
    h = reply.get("reward_hints")
    if h:
        r["hints"] = h
    s = json.dumps(r, default=str)
    if len(s) > 900:
        r = {"ok": r["ok"], "error": r.get("error"), "note": "result truncated"}
    return r


def user_turn_text(step: int, max_steps: int, obs: Dict[str, Any], last_action: Optional[Dict[str, Any]],
                   last_result: Optional[Dict[str, Any]], hint: str = "") -> str:
    parts = [f"Step {step}/{max_steps}."]
    if last_action is not None:
        parts.append("last_action=" + json.dumps(last_action, separators=(",", ":"), ensure_ascii=False))
        parts.append("last_result=" + json.dumps(last_result, separators=(",", ":"), ensure_ascii=False, default=str))
    if hint:
        parts.append("NOTICE: " + hint)
    parts.append(OBS_MARK + json.dumps(summarize_obs(obs), separators=(",", ":"), ensure_ascii=False, default=str))
    parts.append("Reply with one JSON object.")
    return "\n".join(parts)


def build_messages(system: str, history: Sequence[Dict[str, str]], user_text: str, frames: Sequence[Any] = (),
                   window: int = 6) -> List[Dict[str, Any]]:
    """system + the last ``window`` (user, assistant) pairs as text + this turn (text, plus image_url blocks when frames exist)."""
    msgs: List[Dict[str, Any]] = [{"role": "system", "content": system}]
    msgs += [dict(m) for m in list(history)[-2 * window:]]
    if frames:
        content: List[Dict[str, Any]] = [{"type": "text", "text": user_text}]
        content += [f.block() for f in frames]
        msgs.append({"role": "user", "content": content})
    else:
        msgs.append({"role": "user", "content": user_text})
    return msgs


def repair_message(reason: str) -> Dict[str, str]:
    return {"role": "user", "content": f"Your last reply could not be used: {reason}. Reply again with ONE valid JSON object only "
                                       f"(keys: action, args, thought, observation_note, bug_flag, done)."}
