"""Markdown 'day in the life' summary from a simulation log."""
from __future__ import annotations

from typing import Any, Dict, List

from .analysis import npc_events, per_tick, shares


def _bar(v: float, width: int = 10) -> str:
    n = max(0, min(width, int(round(v * width))))
    return "#" * n + "." * (width - n)


def _pct(x: float) -> str:
    return f"{x * 100:.0f}%"


def day_in_the_life(log: Dict[str, Any], max_timeline: int = 40) -> str:
    m = log["meta"]
    rows = per_tick(log)
    out: List[str] = []
    out.append(f"# A day in the life: {m['world']}")
    out.append("")
    out.append(f"{m['start']} to {m['end']} ({m['ticks']} ticks x {m['tick_minutes']} min) · seed {m['seed']} · mode `{m['mode']}` · "
               f"dialogue `{m['dialogue_backend']}` · {len(log['events'])} events")
    if m.get("warnings"):
        out.append("")
        out.append("Warnings: " + "; ".join(m["warnings"]))
    for npc in sorted(log["npcs"]):
        info = log["npcs"][npc]
        fin = log["final"][npc]
        out.append("")
        out.append(f"## {info['display_name']} ({info['role']})")
        out.append("")
        # timeline
        evs = npc_events(log, npc, {"decide", "act", "say", "chat", "perceive", "reflect"})
        lines: List[str] = []
        pending_goal = None
        last_act = None
        i = 0
        while i < len(evs):
            e = evs[i]
            if e["type"] == "decide":
                pending_goal = (e["goal"], e["reason"])
            elif e["type"] == "act":
                key = (e["action"], e["place"])
                if key == last_act and pending_goal is None:
                    i += 1
                    continue
                last_act = key
                why = ""
                if pending_goal:
                    g, r = pending_goal
                    why = " (schedule)" if g == "schedule" else f" (for {g}{', ' + r.split(':')[0] if r.startswith('critical') else ''})"
                pending_goal = None
                said = ""
                for f in evs[i + 1:i + 4]:
                    if f["type"] == "say" and f["tick"] - e["tick"] <= 1:
                        said = f" · \"{f['text']}\""
                        break
                    if f["type"] == "act":
                        break
                place = e["place"].replace("_", " ")
                lines.append(f"- {e['t']} · {e['action'].replace('_', ' ')} at {place}{why}{said}")
            elif e["type"] == "chat":
                lines.append(f"- {e['t']} · chats with **{log['npcs'].get(e['partner'], {}).get('display_name', e['partner'])}**")
            elif e["type"] == "perceive" and e.get("importance", 0) >= 0.5:
                lines.append(f"- {e['t']} · notices: {e['summary']}")
            elif e["type"] == "reflect":
                lines.append(f"- {e['t']} · thinks: _{e['text']}_")
            i += 1
        out.append("**Timeline**")
        out.append("")
        if len(lines) > max_timeline:
            out.extend(lines[:max_timeline])
            out.append(f"- ... {len(lines) - max_timeline} more entries (see the JSON log)")
        else:
            out.extend(lines or ["- (nothing happened)"])
        # time spent
        act = shares([r for r in rows[npc]], "activity")
        pl = shares(rows[npc], "place")
        busy = {k: v for k, v in act.items() if k not in ("between", "arrived")}
        out.append("")
        out.append("**Time spent:** " + ", ".join(f"{k.replace('_', ' ')} {_pct(v)}" for k, v in list(busy.items())[:5]))
        out.append("")
        out.append("**Where:** " + ", ".join(f"{k.replace('_', ' ')} {_pct(v)}" for k, v in list(pl.items())[:4]))
        # needs
        out.append("")
        out.append("**Needs at the end** (start -> end):")
        out.append("")
        out.append("```")
        st = info["start"]["needs"]
        for n, v in fin["needs"].items():
            out.append(f"{n:<8} {_bar(v)} {st.get(n, 0):.2f} -> {v:.2f}")
        out.append("```")
        # relationships
        ch = []
        for who, r in fin["relationships"].items():
            r0 = info["start"]["relationships"].get(who, {"affinity": 0.0, "familiarity": 0.0})
            if abs(r["affinity"] - r0["affinity"]) >= 0.005 or abs(r["familiarity"] - r0["familiarity"]) >= 0.005:
                name = log["npcs"].get(who, {}).get("display_name", who)
                ch.append(f"{name}: affinity {r0['affinity']:+.2f} -> {r['affinity']:+.2f}, familiarity {r0['familiarity']:.2f} -> {r['familiarity']:.2f}")
        if ch:
            out.append("")
            out.append("**Relationships:** " + "; ".join(ch))
        mems = [mm for mm in fin["top_memories"] if not mm["key"].startswith(("reflection:",))][:4]
        if mems:
            out.append("")
            out.append("**On their mind:** " + "; ".join(f"{mm['text']} ({mm['strength']:.2f})" for mm in mems))
        n_say = len(npc_events(log, npc, {"say"}))
        n_dec = len(npc_events(log, npc, {"decide"}))
        out.append("")
        out.append(f"_{n_dec} decisions, {n_say} lines spoken._")
    out.append("")
    return "\n".join(out)
