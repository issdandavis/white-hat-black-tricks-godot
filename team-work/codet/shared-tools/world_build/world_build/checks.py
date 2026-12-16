"""Rule checks shared by op-time admission (World.submit) and whole-world validation."""
import os

from . import geometry as G

EPS = 1e-6
_asset_exists_cache = {}


def entity_poly(e):
    return G.footprint_polygon(e["pos"][0], e["pos"][2], e["footprint"][0], e["footprint"][1],
                               e.get("rot_y", 0.0), e.get("scale", 1.0))


def item_box(kind, item):
    if kind == "entities":
        return G.bbox(entity_poly(item))
    if kind == "paths":
        x0, z0, x1, z1 = G.bbox(item["points"])
        h = item.get("width", 0) / 2
        return (x0 - h, z0 - h, x1 + h, z1 + h)
    if kind == "zones":
        return tuple(item["rect"])
    if kind == "npcs":
        x, z = item["pos"][0], item["pos"][2]
        return (x, z, x, z)
    raise ValueError(kind)


def inside(box, bounds):
    return (box[0] >= bounds[0] - EPS and box[1] >= bounds[1] - EPS and
            box[2] <= bounds[2] + EPS and box[3] <= bounds[3] + EPS)


def vertical_overlap(a, b):
    ay0, by0 = a["pos"][1], b["pos"][1]
    ay1 = ay0 + a.get("height", 1.0) * a.get("scale", 1.0)
    by1 = by0 + b.get("height", 1.0) * b.get("scale", 1.0)
    return min(ay1, by1) - max(ay0, by0) > 1e-4


def asset_exists(cfg, asset):
    if asset.startswith("builtin:"):
        from .model import BUILTIN_ASSETS
        return asset in BUILTIN_ASSETS
    p = cfg.asset_abspath(asset)
    if p not in _asset_exists_cache:
        _asset_exists_cache[p] = os.path.isfile(p)
    return _asset_exists_cache[p]


def problem(rule, message, item_id=None, severity="error", region=None):
    return {"severity": severity, "rule": rule, "message": message, "id": item_id, "region": region}


def check_bounds(cfg, rid, kind, item):
    b = cfg.bounds(rid)
    if kind == "paths":
        box = G.bbox(item["points"])
    else:
        box = item_box(kind, item)
    if not inside(box, b):
        return [problem("bounds", f"{kind[:-1] if kind != 'entities' else 'entity'} {item['id']} extends outside "
                        f"region {rid} {tuple(round(v, 3) for v in b)} (its box is "
                        f"{tuple(round(v, 3) for v in box)}); place it in the region that contains it",
                        item["id"], region=rid)]
    return []


def check_entity(cfg, rid, state, ent, neighbor_states=None, check_assets=True):
    out = check_bounds(cfg, rid, "entities", ent)
    if check_assets and cfg.asset_root and not asset_exists(cfg, ent["asset"]):
        out.append(problem("asset_exists", f"entity {ent['id']}: asset {ent['asset']} not found under "
                           f"{cfg.asset_root}", ent["id"], region=rid))
    if ent.get("solid", True):
        poly = entity_poly(ent)
        for other in state["entities"].values():
            if other["id"] == ent["id"] or not other.get("solid", True):
                continue
            if vertical_overlap(ent, other) and G.polygons_overlap(poly, entity_poly(other)):
                out.append(problem("collision", f"entity {ent['id']} overlaps solid entity {other['id']} "
                                   f"(set solid=false or give it a different pos/height if it should stack)",
                                   ent["id"], region=rid))
        for nrid, nstate in (neighbor_states or {}).items():
            out.extend(_cross_clearance(cfg, rid, ent, poly, nrid, nstate))
    return out


JOINT_PREFIX = "joint:"


def joint_tags(ent):
    """`joint:<id>` tags: entities sharing one may touch across a region border (they still may not overlap)."""
    return {t for t in (ent.get("tags") or []) if t.startswith(JOINT_PREFIX)}


def _cross_clearance(cfg, rid, ent, poly, nrid, nstate):
    out = []
    lim = cfg.min_clearance
    joints = joint_tags(ent)
    for other in nstate["entities"].values():
        if not other.get("solid", True) or not vertical_overlap(ent, other):
            continue
        opoly = entity_poly(other)
        if joints and joints & joint_tags(other) and not G.polygons_overlap(poly, opoly):
            continue  # two pieces of one structure built to connect (same joint:<id> tag): touching is the point
        d = G.polygon_distance(poly, opoly)
        if d < lim - 1e-9:
            out.append(problem("border_clearance", f"entity {ent['id']} ({rid}) is {d:.2f} m from {other['id']} in "
                               f"neighbour region {nrid}; min clearance across borders is {lim:g} m",
                               ent["id"], region=rid))
    return out


def check_path(cfg, rid, path):
    return check_bounds(cfg, rid, "paths", path)


def check_zone(cfg, rid, zone):
    return check_bounds(cfg, rid, "zones", zone)


def npc_total(state):
    return sum(n.get("count", 1) for n in state["npcs"].values())


def check_npc(cfg, rid, state, npc):
    out = check_bounds(cfg, rid, "npcs", npc)
    tot = npc_total(state)
    if tot > cfg.npc_per_region:
        out.append(problem("npc_budget", f"region {rid} would have {tot} NPCs; budget is {cfg.npc_per_region} "
                           f"per region", npc["id"], region=rid))
    return out


def check_item(cfg, rid, state, kind, item, neighbor_states=None, check_assets=True):
    if kind == "entities":
        return check_entity(cfg, rid, state, item, neighbor_states, check_assets)
    if kind == "paths":
        return check_path(cfg, rid, item)
    if kind == "zones":
        return check_zone(cfg, rid, item)
    if kind == "npcs":
        return check_npc(cfg, rid, state, item)
    return []
