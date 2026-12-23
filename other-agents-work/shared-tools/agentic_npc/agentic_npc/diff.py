"""`npc diff`: compare two behavior logs (e.g. before/after a tuning change) and flag big shifts."""
from __future__ import annotations

from typing import Any, Dict, List

from .analysis import npc_events, per_tick, shares

KEYS = ("goal", "activity", "place")


def diff_logs(a: Dict[str, Any], b: Dict[str, Any], threshold_pp: float = 10.0, npcs: List[str] = None) -> Dict[str, Any]:
    if threshold_pp <= 0:
        raise ValueError("threshold_pp must be > 0")
    ma, mb = a["meta"], b["meta"]
    notes = []
    for k in ("seed", "ticks", "tick_minutes", "start", "world", "mode"):
        if ma.get(k) != mb.get(k):
            notes.append(f"meta '{k}' differs: {ma.get(k)!r} vs {mb.get(k)!r} (comparison may be apples to oranges)")
    ra, rb = per_tick(a), per_tick(b)
    ids = sorted(set(a["npcs"]) | set(b["npcs"]))
    if npcs:
        unknown = [n for n in npcs if n not in ids]
        if unknown:
            raise ValueError(f"unknown npc id(s): {unknown}; logs have {ids}")
        ids = [i for i in ids if i in npcs]
    out: Dict[str, Any] = {"threshold_pp": threshold_pp, "notes": notes, "npcs": {}, "flags": []}
    for npc in ids:
        if npc not in a["npcs"] or npc not in b["npcs"]:
            where = "B only" if npc not in a["npcs"] else "A only"
            out["npcs"][npc] = {"status": where}
            out["flags"].append(f"{npc}: present in {where}")
            continue
        rec: Dict[str, Any] = {"status": "both", "hash_a": a["npcs"][npc]["hash"], "hash_b": b["npcs"][npc]["hash"]}
        rec["definition_changed"] = rec["hash_a"] != rec["hash_b"]
        for key in KEYS:
            sa, sb = shares(ra[npc], key), shares(rb[npc], key)
            rows = []
            for k in sorted(set(sa) | set(sb)):
                d = (sb.get(k, 0.0) - sa.get(k, 0.0)) * 100.0
                if abs(d) >= 0.05:
                    rows.append({"value": k, "a_pct": round(sa.get(k, 0.0) * 100, 1), "b_pct": round(sb.get(k, 0.0) * 100, 1), "delta_pp": round(d, 1)})
                if abs(d) >= threshold_pp:
                    out["flags"].append(f"{npc}: time in {key} '{k}' {sa.get(k, 0.0) * 100:.0f}% -> {sb.get(k, 0.0) * 100:.0f}% ({d:+.0f} pp)")
            rec[key] = sorted(rows, key=lambda r: (-abs(r["delta_pp"]), r["value"]))
        first = None
        for x, y in zip(ra[npc], rb[npc]):
            if any(x[k] != y[k] for k in KEYS):
                first = {"tick": x["tick"], "t": x["t"] or y["t"], "a": {k: x[k] for k in KEYS}, "b": {k: y[k] for k in KEYS}}
                break
        rec["first_divergence"] = first
        rec["decisions"] = [len(npc_events(a, npc, {"decide"})), len(npc_events(b, npc, {"decide"}))]
        rec["lines"] = [len(npc_events(a, npc, {"say"})), len(npc_events(b, npc, {"say"}))]
        na, nb = a["final"][npc]["needs"], b["final"][npc]["needs"]
        rec["end_needs_delta"] = {k: round(nb.get(k, 0) - na.get(k, 0), 3) for k in sorted(set(na) | set(nb))}
        for k, v in rec["end_needs_delta"].items():
            if abs(v) * 100 >= threshold_pp * 2:
                out["flags"].append(f"{npc}: end {k} {na.get(k, 0):.2f} -> {nb.get(k, 0):.2f}")
        out["npcs"][npc] = rec
    out["changed"] = bool(out["flags"])
    return out


def to_markdown(d: Dict[str, Any], label_a: str = "A", label_b: str = "B") -> str:
    out = [f"# NPC behavior diff: {label_a} -> {label_b}", ""]
    out.append(f"Flag threshold: {d['threshold_pp']} percentage points of time. "
               + ("**CHANGED**" if d["changed"] else "No shifts over threshold."))
    for n in d["notes"]:
        out.append(f"- note: {n}")
    if d["flags"]:
        out.append("")
        out.append("## Flags")
        out.extend(f"- {f}" for f in d["flags"])
    for npc, r in d["npcs"].items():
        out.append("")
        out.append(f"## {npc}")
        if r["status"] != "both":
            out.append(f"- {r['status']}")
            continue
        out.append(f"- definition {'changed' if r['definition_changed'] else 'unchanged'} ({r['hash_a']} -> {r['hash_b']}); "
                   f"decisions {r['decisions'][0]} -> {r['decisions'][1]}; lines {r['lines'][0]} -> {r['lines'][1]}")
        fd = r["first_divergence"]
        if fd:
            out.append(f"- first divergence at {fd['t']} (tick {fd['tick']}): "
                       f"{fd['a']['goal']}/{fd['a']['activity']}@{fd['a']['place']} vs {fd['b']['goal']}/{fd['b']['activity']}@{fd['b']['place']}")
        else:
            out.append("- identical tick-by-tick behavior")
        for key in ("goal", "activity", "place"):
            rows = [x for x in r[key] if abs(x["delta_pp"]) >= 1.0][:6]
            if rows:
                out.append(f"- {key}: " + ", ".join(f"{x['value']} {x['a_pct']:.0f}%->{x['b_pct']:.0f}% ({x['delta_pp']:+.0f})" for x in rows))
        nd = {k: v for k, v in r["end_needs_delta"].items() if abs(v) >= 0.01}
        if nd:
            out.append("- end needs: " + ", ".join(f"{k} {v:+.2f}" for k, v in nd.items()))
    out.append("")
    return "\n".join(out)
