"""Diff two snapshots: per region, what was added, removed or changed (field by field)."""

IGNORE = {"seq", "by"}


def _index(state):
    out = {k: dict(state[k]) for k in ("entities", "paths", "npcs")}
    out["zones"] = {z["id"]: z for z in state["zones"]}
    return out


def diff_snapshots(a, b):
    res = {"from": a.get("name"), "to": b.get("name"), "regions": {}, "totals": {"added": 0, "removed": 0, "changed": 0}}
    for rid in sorted(set(a["regions"]) | set(b["regions"])):
        sa = _index(a["regions"].get(rid, {"state": {"entities": {}, "paths": {}, "npcs": {}, "zones": []}})["state"])
        sb = _index(b["regions"].get(rid, {"state": {"entities": {}, "paths": {}, "npcs": {}, "zones": []}})["state"])
        rd = {}
        for kind in ("entities", "paths", "npcs", "zones"):
            x, y = sa[kind], sb[kind]
            added = sorted(set(y) - set(x))
            removed = sorted(set(x) - set(y))
            changed = {}
            for k in sorted(set(x) & set(y)):
                fields = {f: [x[k].get(f), y[k].get(f)] for f in set(x[k]) | set(y[k])
                          if f not in IGNORE and x[k].get(f) != y[k].get(f)}
                if fields:
                    changed[k] = fields
            if added or removed or changed:
                rd[kind] = {"added": added, "removed": removed, "changed": changed}
                res["totals"]["added"] += len(added)
                res["totals"]["removed"] += len(removed)
                res["totals"]["changed"] += len(changed)
        if rd:
            ha = a["regions"].get(rid, {}).get("head_seq", 0)
            hb = b["regions"].get(rid, {}).get("head_seq", 0)
            rd["head_seq"] = [ha, hb]
            res["regions"][rid] = rd
    return res


def diff_markdown(d):
    lines = [f"# World diff: {d['from']} -> {d['to']}", "",
             f"Added {d['totals']['added']}, removed {d['totals']['removed']}, changed {d['totals']['changed']}.", ""]
    if not d["regions"]:
        lines.append("No differences.")
    for rid, rd in d["regions"].items():
        lines.append(f"## {rid} (seq {rd['head_seq'][0]} -> {rd['head_seq'][1]})")
        for kind in ("entities", "paths", "npcs", "zones"):
            if kind not in rd:
                continue
            k = rd[kind]
            if k["added"]:
                lines.append(f"- {kind} added: {', '.join(k['added'])}")
            if k["removed"]:
                lines.append(f"- {kind} removed: {', '.join(k['removed'])}")
            for iid, f in k["changed"].items():
                lines.append(f"- {kind} changed {iid}: " + "; ".join(f"{fk} {v[0]} -> {v[1]}" for fk, v in sorted(f.items())))
        lines.append("")
    return "\n".join(lines)
