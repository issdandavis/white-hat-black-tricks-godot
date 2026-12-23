"""Style-rule hooks so an art-direction agent can add rules without touching this package.

Two ways to add rules:

1. Declarative JSON (always loaded): drop a file in <world>/rules/*.json containing a list of rules or
   {"rules": [...]}. Each rule: {"id": "...", "type": "<type>", "severity": "warning"|"error", ...}.
   Built-in types:
     tag_allowed_zones     {"tag": "tree", "zones": ["grass", "park"]}       entity with tag must stand on one of zones
     zone_forbids_tags     {"zone": "water", "tags": ["bench", "tree"]}     no entity with these tags on that zone
     asset_prefix_in_zone  {"zone": "caferow", "prefixes": ["props/cafe/"], "tag": "prop"(optional)}
     max_per_region        {"tag": "lamp", "max": 10}
     min_spacing           {"tag": "lamp", "meters": 8}                    same-tag entities at least this far apart
     require_any_tag       {"tags": ["prop", "building", "nature", "street"]}
     npc_allowed_zones     {"zones": ["sidewalk", "plaza", "park"], "archetype_prefix": "student"(optional)}

2. Python hooks (opt-in): a module that defines `register(registry)` and calls
   `registry.add(name, fn, severity="warning")`, or defines `RULES = [fn, ...]`.
   fn(view: WorldView, rule: dict) yields dicts {"message", "region", "id"} or plain strings.
   Loaded from `wb validate --rules-module path.py`, or from <world>/rules/*.py ONLY when world.json has
   "allow_python_rules": true (Python rules run code, so they must be switched on deliberately).
"""
import glob
import importlib.util
import json
import math
import os

from . import checks as C
from . import geometry as G
from .errors import BadInput


class WorldView:
    """Read-only helpers over a snapshot for rules."""

    def __init__(self, snap, cfg):
        self.snap, self.cfg = snap, cfg

    def regions(self):
        return self.snap["regions"]

    def entities(self):
        for rid, r in self.snap["regions"].items():
            for e in r["state"]["entities"].values():
                yield rid, e

    def npcs(self):
        for rid, r in self.snap["regions"].items():
            for n in r["state"]["npcs"].values():
                yield rid, n

    def paths(self):
        for rid, r in self.snap["regions"].items():
            for p in r["state"]["paths"].values():
                yield rid, p

    def zone_at(self, x, z):
        try:
            rid = self.cfg.region_at(x, z)
        except BadInput:
            return None
        hit = None
        for zn in self.snap["regions"][rid]["state"]["zones"]:
            x0, z0, x1, z1 = zn["rect"]
            if x0 - 1e-9 <= x <= x1 + 1e-9 and z0 - 1e-9 <= z <= z1 + 1e-9:
                hit = zn["zone"]
        return hit


class Registry:
    def __init__(self):
        self.rules = []  # (name, fn, severity, rule_dict)

    def add(self, name, fn, severity="warning", rule=None):
        if severity not in ("warning", "error"):
            raise BadInput(f"rule {name}: severity must be 'warning' or 'error'")
        self.rules.append((name, fn, severity, rule or {}))


def _need(rule, *keys):
    for k in keys:
        if k not in rule:
            raise BadInput(f"style rule {rule.get('id', rule.get('type'))}: missing field {k!r}")


def _r_tag_allowed_zones(v, rule):
    for rid, e in v.entities():
        if rule["tag"] in e["tags"]:
            z = v.zone_at(e["pos"][0], e["pos"][2])
            if z not in rule["zones"]:
                yield {"region": rid, "id": e["id"], "message": f"{e['id']} (tag {rule['tag']}) stands on "
                       f"{z or 'unpainted ground'}; allowed: {', '.join(rule['zones'])}"}


def _r_zone_forbids_tags(v, rule):
    bad = set(rule["tags"])
    for rid, e in v.entities():
        hit = bad & set(e["tags"])
        if hit and v.zone_at(e["pos"][0], e["pos"][2]) == rule["zone"]:
            yield {"region": rid, "id": e["id"], "message": f"{e['id']} has tag(s) {', '.join(sorted(hit))}, "
                   f"not allowed on {rule['zone']}"}


def _r_asset_prefix_in_zone(v, rule):
    for rid, e in v.entities():
        if rule.get("tag") and rule["tag"] not in e["tags"]:
            continue
        if v.zone_at(e["pos"][0], e["pos"][2]) == rule["zone"] and \
                not any(e["asset"].startswith(p) for p in rule["prefixes"]):
            yield {"region": rid, "id": e["id"], "message": f"{e['id']} uses {e['asset']}; in {rule['zone']} "
                   f"use assets under {', '.join(rule['prefixes'])}"}


def _r_max_per_region(v, rule):
    for rid, r in v.regions().items():
        n = sum(1 for e in r["state"]["entities"].values() if rule["tag"] in e["tags"])
        if n > rule["max"]:
            yield {"region": rid, "id": None, "message": f"{rid} has {n} '{rule['tag']}' entities (max {rule['max']})"}


def _r_min_spacing(v, rule):
    items = [(rid, e) for rid, e in v.entities() if rule["tag"] in e["tags"]]
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (ra, a), (rb, b) = items[i], items[j]
            d = math.hypot(a["pos"][0] - b["pos"][0], a["pos"][2] - b["pos"][2])
            if d < rule["meters"]:
                yield {"region": ra, "id": a["id"], "message": f"'{rule['tag']}' {a['id']} and {b['id']} are "
                       f"{d:.1f} m apart (min {rule['meters']} m)"}


def _r_require_any_tag(v, rule):
    want = set(rule["tags"])
    for rid, e in v.entities():
        if not want & set(e["tags"]):
            yield {"region": rid, "id": e["id"], "message": f"{e['id']} needs one of the tags {', '.join(sorted(want))}"}


def _r_npc_allowed_zones(v, rule):
    for rid, n in v.npcs():
        if rule.get("archetype_prefix") and not n["archetype"].startswith(rule["archetype_prefix"]):
            continue
        z = v.zone_at(n["pos"][0], n["pos"][2])
        if z not in rule["zones"]:
            yield {"region": rid, "id": n["id"], "message": f"npc spawn {n['id']} ({n['archetype']}) is on "
                   f"{z or 'unpainted ground'}; allowed: {', '.join(rule['zones'])}"}


BUILTIN = {
    "tag_allowed_zones": (_r_tag_allowed_zones, ("tag", "zones")),
    "zone_forbids_tags": (_r_zone_forbids_tags, ("zone", "tags")),
    "asset_prefix_in_zone": (_r_asset_prefix_in_zone, ("zone", "prefixes")),
    "max_per_region": (_r_max_per_region, ("tag", "max")),
    "min_spacing": (_r_min_spacing, ("tag", "meters")),
    "require_any_tag": (_r_require_any_tag, ("tags",)),
    "npc_allowed_zones": (_r_npc_allowed_zones, ("zones",)),
}


def load_json_rules(reg, path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise BadInput(f"style rules file {path} is not valid JSON: {e}")
    rules = data.get("rules") if isinstance(data, dict) else data
    if not isinstance(rules, list):
        raise BadInput(f"{path}: expected a list of rules or {{\"rules\": [...]}}")
    for i, r in enumerate(rules):
        if not isinstance(r, dict) or r.get("type") not in BUILTIN:
            raise BadInput(f"{path} rule {i}: unknown type {r.get('type') if isinstance(r, dict) else r!r}; "
                           f"known: {', '.join(sorted(BUILTIN))}")
        fn, need = BUILTIN[r["type"]]
        _need(r, *need)
        reg.add(r.get("id") or f"{os.path.basename(path)}#{i}:{r['type']}", fn, r.get("severity", "warning"), r)


def load_py_rules(reg, path):
    if not os.path.isfile(path):
        raise BadInput(f"rules module {path} not found")
    spec = importlib.util.spec_from_file_location(f"wb_rules_{abs(hash(path))}", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:  # noqa: BLE001 - report any error in someone else's rule file clearly
        raise BadInput(f"rules module {path} failed to load: {type(e).__name__}: {e}")
    if hasattr(mod, "register"):
        mod.register(reg)
    for fn in getattr(mod, "RULES", []):
        reg.add(getattr(fn, "__name__", "rule"), fn, getattr(fn, "severity", "warning"))


def build_registry(world_dir, cfg, modules=()):
    reg = Registry()
    for p in sorted(glob.glob(os.path.join(world_dir, "rules", "*.json"))):
        load_json_rules(reg, p)
    if cfg.raw.get("allow_python_rules"):
        for p in sorted(glob.glob(os.path.join(world_dir, "rules", "*.py"))):
            load_py_rules(reg, p)
    for m in modules:
        load_py_rules(reg, m)
    return reg


def run_rules(reg, view):
    out = []
    for name, fn, sev, rule in reg.rules:
        try:
            for hit in fn(view, rule) or ():
                if isinstance(hit, str):
                    hit = {"message": hit}
                out.append(C.problem(f"style:{name}", hit.get("message", str(hit)), hit.get("id"), sev,
                                     hit.get("region")))
        except Exception as e:  # noqa: BLE001 - a broken rule must not hide the other results
            out.append(C.problem(f"style:{name}", f"rule crashed: {type(e).__name__}: {e}", None, "error"))
    return out


_ = G  # geometry is available to rule authors via world_build.geometry
