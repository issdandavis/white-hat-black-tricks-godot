"""NPC spawn points reference NPC archetypes by an opaque string id.

Convention: "<archetype>" or "<archetype>.<variant>", e.g. "student.skater". The part before the first
"." is the archetype. world_build never needs to understand NPCs; it just stores the ref.

Optional check against the sibling package shared-tools/agentic_npc (its built-in archetypes, from
agentic_npc.list_archetypes()), controlled by world.json "npc_registry":
  "auto" (default)   check when agentic_npc is importable; unknown archetypes are warnings
  "agentic_npc"      always check; unknown archetypes (or a missing package) are errors
  "off"              never check
Extra ids that should count as known (e.g. hand-written NPC definitions such as "mara") can be listed
in world.json "npc_known_ids": [...].
"""
import os
import sys

from . import checks as C

AGENTIC_NPC_DIR = os.environ.get("WB_AGENTIC_NPC_DIR", "/workspace/shared-tools/agentic_npc")
_cache = {}


def agentic_npc_archetypes(pkg_dir=None):
    """Set of archetype ids from agentic_npc, or None if the package can't be imported."""
    pkg_dir = pkg_dir or AGENTIC_NPC_DIR
    if pkg_dir in _cache:
        return _cache[pkg_dir]
    ids = None
    if os.path.isdir(os.path.join(pkg_dir, "agentic_npc")):
        added = pkg_dir not in sys.path
        if added:
            sys.path.insert(0, pkg_dir)
        try:
            import agentic_npc  # noqa: WPS433
            ids = {a["archetype_id"] for a in agentic_npc.list_archetypes() if a.get("archetype_id")}
        except Exception:  # noqa: BLE001 - a broken sibling package just means "no registry"
            ids = None
        finally:
            if added:
                sys.path.remove(pkg_dir)
    _cache[pkg_dir] = ids
    return ids


def base_archetype(ref):
    return ref.split(".", 1)[0]


def check_archetypes(snap, known=None, mode=None, extra_ids=None):
    """Issues for NPC spawns whose archetype isn't known. `known` (callable) overrides the registry."""
    world = snap.get("world", {}) or {}
    mode = mode or world.get("npc_registry", "auto")
    if mode == "off":
        return []
    extra = set(extra_ids or world.get("npc_known_ids", []) or [])
    severity = "error" if mode == "agentic_npc" else "warning"
    if known is None:
        ids = agentic_npc_archetypes()
        if ids is None:
            if mode == "agentic_npc":
                return [C.problem("npc_registry", f"npc_registry is 'agentic_npc' but it can't be imported from "
                                  f"{AGENTIC_NPC_DIR}", None, "error")]
            return []

        def known(ref):
            return ref in extra or base_archetype(ref) in ids or base_archetype(ref) in extra
        hint = ", ".join(sorted(ids))
    else:
        severity = "error"
        hint = "the supplied registry"
    out = []
    for rid, r in snap["regions"].items():
        for n in r["state"]["npcs"].values():
            if not known(n["archetype"]):
                out.append(C.problem("npc_archetype", f"npc spawn {n['id']}: archetype {base_archetype(n['archetype'])!r} "
                                     f"(from {n['archetype']!r}) is not defined in agentic_npc; known: {hint}",
                                     n["id"], severity, rid))
    return out
