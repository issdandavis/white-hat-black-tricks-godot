"""Whole-world validation over a snapshot: built-in checks + style rules. Returns a list of issues."""
import math

from . import checks as C
from . import geometry as G
from . import licenses
from . import npc_refs
from . import stylerules as S

PORT_EPS = 0.01


def _endpoint_border(cfg, rid, pt):
    """Which edge (N/S/E/W) of rid a path endpoint sits on, or None."""
    x0, z0, x1, z1 = cfg.bounds(rid)
    x, z = pt
    out = []
    if abs(x - x0) <= PORT_EPS:
        out.append("W")
    if abs(x - x1) <= PORT_EPS:
        out.append("E")
    if abs(z - z0) <= PORT_EPS:
        out.append("N")
    if abs(z - z1) <= PORT_EPS:
        out.append("S")
    return out


def check_ports(cfg, snap):
    """Every path end on a shared border must meet a path end in the neighbour (within port_tolerance)."""
    issues = []
    regions = snap["regions"]
    for rid, r in regions.items():
        for p in r["state"]["paths"].values():
            for end in (p["points"][0], p["points"][-1]):
                for d in _endpoint_border(cfg, rid, end):
                    n = cfg.neighbor(rid, d)
                    if n is None:
                        issues.append(C.problem("path_leaves_world", f"path {p['id']} ends on the world's outer "
                                                f"{d} edge at ({end[0]:g}, {end[1]:g})", p["id"], "warning", rid))
                        continue
                    best, match = math.inf, None
                    for q in regions[n]["state"]["paths"].values():
                        for e2 in (q["points"][0], q["points"][-1]):
                            dd = math.hypot(e2[0] - end[0], e2[1] - end[1])
                            if dd < best:
                                best, match = dd, q
                    if match is None or best > cfg.port_tolerance:
                        built = regions[n]["head_seq"] > 0
                        issues.append(C.problem(
                            "path_port", f"path {p['id']} reaches the {d} border of {rid} at ({end[0]:g}, {end[1]:g}) "
                            f"but {n} has no path end within {cfg.port_tolerance:g} m"
                            + ("" if built else " (neighbour not built yet)"),
                            p["id"], "error" if built else "warning", rid))
                    elif match["kind"] != p["kind"]:
                        issues.append(C.problem("path_kind", f"path {p['id']} ({p['kind']}) meets {match['id']} "
                                                f"({match['kind']}) at the {rid}/{n} border", p["id"], "warning", rid))
    return issues


def validate_snapshot(world, snap, rule_modules=(), check_assets=True, include_integrity=True, catalog=None):
    cfg = world.cfg
    issues = []
    if include_integrity:
        for rid, v in world.verify().items():
            if not v["ok"]:
                issues.append(C.problem("integrity", v["error"], None, "error", rid))
    regions = snap["regions"]
    seen = {}
    total_npc = 0
    for rid, r in regions.items():
        st = r["state"]
        nbs = {n: regions[n]["state"] for n in cfg.neighbors(rid).values()}
        for kind in ("entities", "paths", "npcs"):
            for iid, it in st[kind].items():
                if iid in seen:
                    issues.append(C.problem("duplicate_id", f"id {iid} is used in {seen[iid]} and {rid}; ids must "
                                            "be unique world-wide for export", iid, "error", rid))
                seen[iid] = rid
                if kind == "entities":
                    probs = C.check_entity(cfg, rid, st, it, None, check_assets)
                    if cfg.seam_dirs_touched(rid, C.item_box("entities", it)):
                        poly = C.entity_poly(it)
                        for n in {cfg.neighbor(rid, d) for d in cfg.seam_dirs_touched(rid, C.item_box("entities", it))}:
                            if rid < n:  # report each cross-border pair once
                                probs += C._cross_clearance(cfg, rid, it, poly, n, nbs[n])
                else:
                    probs = C.check_bounds(cfg, rid, kind, it)
                issues += probs
        for z in st["zones"]:
            issues += C.check_zone(cfg, rid, z)
        n_npc = C.npc_total(st)
        total_npc += n_npc
        if n_npc > cfg.npc_per_region:
            issues.append(C.problem("npc_budget", f"{rid} has {n_npc} NPCs (budget {cfg.npc_per_region} per region)",
                                    None, "error", rid))
        # soft checks: things blocking paths, NPCs spawning inside solid props
        for e in st["entities"].values():
            if not e.get("solid", True) or "allow_on_path" in e["tags"]:
                continue
            poly = C.entity_poly(e)
            for p in st["paths"].values():
                if G.polyline_polygon_distance(p["points"], poly) < p["width"] / 2 - 1e-6:
                    issues.append(C.problem("blocks_path", f"solid entity {e['id']} sits on {p['kind']} {p['id']} "
                                            "(tag it allow_on_path if intended)", e["id"], "warning", rid))
            for n in st["npcs"].values():
                if G.point_in_polygon((n["pos"][0], n["pos"][2]), poly) and C.vertical_overlap(
                        e, {"pos": n["pos"], "height": 1.8}):
                    issues.append(C.problem("npc_inside_prop", f"npc spawn {n['id']} is inside {e['id']}",
                                            n["id"], "warning", rid))
    if total_npc > cfg.npc_total:
        issues.append(C.problem("npc_budget", f"world has {total_npc} NPCs (total budget {cfg.npc_total})",
                                None, "error"))
    issues += check_ports(cfg, snap)
    issues += licenses.check_entities(cfg, snap, catalog=catalog)
    issues += npc_refs.check_archetypes(snap)
    reg = S.build_registry(world.dir, cfg, rule_modules)
    issues += S.run_rules(reg, S.WorldView(snap, cfg))
    return issues


def summarize(issues):
    e = sum(1 for i in issues if i["severity"] == "error")
    w = sum(1 for i in issues if i["severity"] == "warning")
    return {"errors": e, "warnings": w, "ok": e == 0}
