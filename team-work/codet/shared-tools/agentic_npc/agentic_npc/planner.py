"""Tiny GOAP planner (uniform-cost search over (place, facts)). Mirrored in npc_brain.gd.

A plan is a list of steps ``{"action": id, "place": place_id}``. Moving is implicit: a step at another place costs
travel time. Only goal-relevant actions are expanded (actions that restore the goal need, plus actions whose
``post`` facts enable them), which keeps the search tiny and deterministic.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

from .definition import format_affordance


def candidate_places(a: Dict[str, Any], here: str, d: Dict[str, Any], world, minute: int) -> List[str]:
    if a["affordance"] is None and not a["at_home"]:
        return [here]
    if a["at_home"]:
        home = d["identity"].get("home")
        if home is None or not world.has(home):
            return []
        if a["affordance"] and not world.can_use(home, format_affordance(a["affordance"], d), minute, d["id"]):
            return []
        return [home]
    aff = format_affordance(a["affordance"], d)
    home = d["identity"].get("home")
    return [p for p in world.place_ids
            if world.can_use(p, aff, minute, d["id"]) and world.is_open(p, minute) and (not world.is_private(p) or p == home)]


def relevant_actions(need: str, actions: Dict[str, Dict[str, Any]], max_depth: int) -> Tuple[List[str], List[str]]:
    """(satisfiers, enablers) for a need, both sorted by id. schedule_only actions are never used."""
    actions = {k: v for k, v in actions.items() if not v["schedule_only"]}
    sat = sorted(aid for aid, a in actions.items() if a["needs"].get(need, 0) > 0)
    wanted = set()
    for aid in sat:
        wanted.update(actions[aid]["pre"])
    enablers: List[str] = []
    for _ in range(max_depth):
        grew = False
        for aid in sorted(actions):
            a = actions[aid]
            if aid in enablers or not (set(a["post"]) & wanted):
                continue
            enablers.append(aid)
            wanted.update(a["pre"])
            grew = True
        if not grew:
            break
    return sat, sorted(enablers)


def plan_need(need: str, d: Dict[str, Any], actions: Dict[str, Dict[str, Any]], world, here: str,
              facts: frozenset, minute: int, core: Dict[str, Any],
              place_bias: Optional[Callable[[Dict[str, Any], str], float]] = None) -> Optional[Dict[str, Any]]:
    """Cheapest plan that ends with an action restoring ``need``. Returns {steps, cost} or None.

    ``place_bias(action, place) -> cost delta`` lets full mode prefer places (e.g. where friends usually are).
    Core mode (and the Godot addon) passes None.
    """
    max_depth = int(core["max_plan_depth"])
    sat, enablers = relevant_actions(need, actions, max_depth)
    if not sat:
        return None
    speed = float(d["identity"]["speed"])
    tcpm = float(core["travel_cost_per_minute"])
    eff = float(core["effectiveness_cost"])
    expand = sorted(set(sat) | set(enablers))
    # frontier entries: [cost, depth, signature, terminal, place, facts, steps]
    frontier: List[list] = [[0.0, 0, "", False, here, facts, []]]
    closed = set()
    while frontier:
        best_i = 0
        for i in range(1, len(frontier)):
            if _less(frontier[i], frontier[best_i]):
                best_i = i
        cost, depth, sig, terminal, place, fs, steps = frontier.pop(best_i)
        if terminal:
            return {"steps": steps, "cost": cost}
        key = (place, fs)
        if key in closed:
            continue
        closed.add(key)
        if depth >= max_depth:
            continue
        for aid in expand:
            a = actions[aid]
            if not set(a["pre"]) <= fs:
                continue
            is_sat = aid in sat
            new_fs = frozenset((set(fs) - set(a["del"])) | set(a["post"]))
            if not is_sat and new_fs == fs:
                continue
            for p in candidate_places(a, place, d, world, minute):
                dx = world.distance(place, p)
                c = cost + float(a["cost"]) + (dx / speed / 60.0) * tcpm
                if is_sat:
                    c += eff / float(a["needs"][need])
                if place_bias is not None:
                    c += place_bias(a, p)
                    if c < cost:
                        c = cost
                st = steps + [{"action": aid, "place": p}]
                s2 = sig + ("|" if sig else "") + aid + "@" + p
                frontier.append([c, depth + 1, s2, is_sat, p, new_fs, st])
    return None


def _less(x: list, y: list) -> bool:
    if x[0] != y[0]:
        return x[0] < y[0]
    if x[1] != y[1]:
        return x[1] < y[1]
    return x[2] < y[2]


def validate_plan(steps, world, forbidden=None) -> List[str]:
    """Problems with a planner output (empty list = OK). HARD RULE: a plan may only target world places,
    never the player (no follow-player goals)."""
    from .definition import FOLLOW_RE, _mentions_player
    out = []
    for i, s in enumerate(steps or []):
        place = s.get("place")
        if ((forbidden is not None and place in forbidden) or _mentions_player(place or "") or "target" in s
                or FOLLOW_RE.search(str(s.get("action", "")))):
            out.append(f"step {i} ({s.get('action')}@{place}) targets the player; NPCs never follow Jules")
        elif not world.has(place):
            out.append(f"step {i} targets unknown place '{place}'")
    return out
