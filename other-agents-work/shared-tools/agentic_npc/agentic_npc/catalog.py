"""The built-in action/need catalog (data/catalog.json) shared by the Python brain and the Godot addon."""
from __future__ import annotations

import copy
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

DATA_DIR = Path(__file__).resolve().parent / "data"
CATALOG_PATH = DATA_DIR / "catalog.json"

ACTION_DEFAULTS = {"label": "", "affordance": None, "at_home": False, "pre": [], "post": [], "del": [],
                   "needs": {}, "min_ticks": 1, "max_ticks": 1, "line_pool": None, "tags": [], "commit": False, "decay_mult": {}, "schedule_only": False, "gesture": "gesture"}


@lru_cache(maxsize=1)
def _raw() -> Dict[str, Any]:
    with open(CATALOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_catalog() -> Dict[str, Any]:
    """A fresh deep copy of the catalog: {core, needs, trait_needs, actions(list)}."""
    return copy.deepcopy(_raw())


def core() -> Dict[str, Any]:
    return dict(_raw()["core"])


def need_ids() -> List[str]:
    return list(_raw()["needs"])


def normalize_action(a: Dict[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(ACTION_DEFAULTS)
    out.update(copy.deepcopy(a))
    if not out["label"]:
        out["label"] = out["id"].replace("_", " ")
    if out["line_pool"] is None:
        out["line_pool"] = out["id"]
    return out


def catalog_actions() -> Dict[str, Dict[str, Any]]:
    return {a["id"]: normalize_action(a) for a in _raw()["actions"]}


def actions_for(defn: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Actions this NPC may use (catalog + its custom actions), keyed by id, restricted to actions.allowed."""
    allc = catalog_actions()
    for c in defn.get("actions", {}).get("custom", []):
        allc[c["id"]] = normalize_action(c)
    return {aid: allc[aid] for aid in sorted(defn["actions"]["allowed"]) if aid in allc}
