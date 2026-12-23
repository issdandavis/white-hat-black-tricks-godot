"""`npc inspect`: explain why an NPC picked a goal (full score breakdown of every candidate)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from . import timeutil
from .analysis import npc_events

COMPONENT_ORDER = ["weight", "urgency", "trait_mod", "drive_mult", "adherence", "priority", "base", "memory", "inertia", "jitter"]


def find_decision(log: Dict[str, Any], npc: str, tick: Optional[int] = None, at: Optional[str] = None) -> Optional[Dict[str, Any]]:
    decs = npc_events(log, npc, {"decide"})
    if not decs:
        return None
    if tick is None and at is None:
        return decs[-1]
    if at is not None:
        want = timeutil.parse_dtime(at)
        best = None
        for d in decs:
            if timeutil.parse_dtime(d["t"]) <= want:
                best = d
        return best
    best = None
    for d in decs:
        if d["tick"] <= tick:
            best = d
    return best


def explain(dec: Dict[str, Any]) -> str:
    cands = dec.get("candidates") or []
    if not cands:
        return f"{dec['t']} {dec['npc']}: chose '{dec['goal']}' (log was written without candidate breakdowns)"
    feas = [c for c in cands if c["feasible"]]
    lines = [f"{dec['t']} · {dec['npc']} chose **{dec['goal']}** (score {dec['total']:.3f}) · trigger: {dec['reason']}"]
    plan = " -> ".join(f"{s['action']}@{s['place']}" for s in dec["plan"])
    lines.append(f"plan: {plan}")
    if len(feas) > 1:
        ru = feas[1]
        lines.append(f"runner-up: {ru['goal']} ({ru['total']:.3f}), margin {dec['total'] - ru['total']:.3f}")
    lines.append("needs: " + ", ".join(f"{k} {v:.2f}" for k, v in dec["needs"].items()))
    lines.append("")
    lines.append("| rank | goal | total | " + " | ".join(COMPONENT_ORDER) + " | plan |")
    lines.append("|---|---|---|" + "---|" * len(COMPONENT_ORDER) + "---|")
    for i, c in enumerate(cands, 1):
        comp = c["components"]
        cells = [f"{comp[k]:.3f}" if k in comp else "" for k in COMPONENT_ORDER]
        pl = " -> ".join(f"{s['action']}@{s['place']}" for s in c["plan"]) if c["plan"] else "**no plan (infeasible)**"
        lines.append(f"| {i} | {c['goal']} | {c['total']:.3f} | " + " | ".join(cells) + f" | {pl} |")
    lines.append("")
    lines.append("total = base + memory + inertia + jitter; need base = weight x urgency x trait_mod x drive_mult, "
                 "urgency = (1 - need)^exponent; schedule base = adherence x (schedule_base + k x conscientiousness) x drive x priority.")
    return "\n".join(lines)


def decision_list(log: Dict[str, Any], npc: str) -> str:
    out = [f"decisions for {npc}:", "", "| time | tick | trigger | goal | score | margin | plan |", "|---|---|---|---|---|---|---|"]
    for d in npc_events(log, npc, {"decide"}):
        feas = [c for c in d.get("candidates", []) if c["feasible"]]
        margin = f"{d['total'] - feas[1]['total']:.3f}" if len(feas) > 1 else ""
        plan = " -> ".join(f"{s['action']}@{s['place']}" for s in d["plan"])
        out.append(f"| {d['t']} | {d['tick']} | {d['reason']} | {d['goal']} | {d['total']:.3f} | {margin} | {plan} |")
    return "\n".join(out)


def as_json(dec: Dict[str, Any]) -> Dict[str, Any]:
    return {k: dec[k] for k in ("tick", "t", "npc", "reason", "goal", "total", "plan", "needs", "candidates") if k in dec}


def goals_matching(log: Dict[str, Any], npc: str, goal: str) -> List[Dict[str, Any]]:
    return [d for d in npc_events(log, npc, {"decide"}) if d["goal"] == goal]
