"""Build the merged world + normalized definitions for a package and run seeded multi-day simulations,
recording one row per NPC per tick (the same record shape the headless-Godot run produces)."""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from agentic_npc import World, load_definitions, validate_definition, timeutil
from agentic_npc.brain import NpcBrain
from agentic_npc.dialogue import TemplateBackend, reset_backend
from agentic_npc.errors import DefinitionError, Issue

from .package import Package, PackageError

KEEP_EVENTS = ("act", "act_end", "use_object", "blocked", "decide", "arrive", "move")


@dataclass
class Context:
    pkg: Package
    world_data: Dict[str, Any]
    defs: List[Dict[str, Any]]                 # normalized, primary first
    definition_issues: List[Issue] = field(default_factory=list)

    @property
    def world(self) -> World:
        if not hasattr(self, "_world"):
            self._world = World(copy.deepcopy(self.world_data), source=f"<{self.pkg.id} merged world>")
        return self._world

    def new_world(self) -> World:
        return World(copy.deepcopy(self.world_data), source=f"<{self.pkg.id} merged world>")

    @property
    def primary(self) -> Dict[str, Any]:
        return self.defs[0]


def merge_world(pkg: Package, base_world: Any = None) -> Dict[str, Any]:
    """Base world (builtin / path) filtered by keep_base_places + the package overlay. Pure data, validated by World()."""
    man = pkg.manifest
    src = base_world if base_world is not None else man.get("base_world", "builtin")
    if src in (None, "builtin"):
        data = copy.deepcopy(World.load().data)
    elif isinstance(src, dict):
        data = copy.deepcopy(src)
    else:
        p = Path(src)
        if not p.is_absolute() and not p.exists():
            p = pkg.root / src
        data = copy.deepcopy(World.load(p).data)
    keep = man.get("keep_base_places")
    if keep is not None:
        ks = set(keep)
        data["places"] = [p for p in data["places"] if p["id"] in ks]
        data["objects"] = [o for o in data.get("objects", []) if o["place"] in ks]
        data["events"] = [e for e in data.get("events", []) if all(x in ks for x in e.get("places", []))]
    have = {p["id"] for p in data["places"]}
    issues: List[Issue] = []
    for i, p in enumerate(pkg.overlay.get("places", [])):
        if p["id"] in have:
            issues.append(Issue(f"overlay.places[{i}].id", f"place id '{p['id']}' already exists in the base world"))
        have.add(p["id"])
        data["places"].append(p)
    oids = {o["id"] for o in data.get("objects", [])}
    for i, o in enumerate(pkg.overlay.get("objects", [])):
        if o["id"] in oids:
            issues.append(Issue(f"overlay.objects[{i}].id", f"object id '{o['id']}' already exists in the base world"))
        oids.add(o["id"])
        data.setdefault("objects", []).append(o)
    data.setdefault("events", []).extend(pkg.overlay.get("events", []))
    if not data["events"]:
        data.pop("events")
    if not data.get("objects"):
        data.pop("objects", None)
    if issues:
        raise PackageError(str(pkg.root), issues)
    data["id"] = man.get("world_id") or f"{data['id']}_{pkg.id}"[:40]
    return data


def build_context(pkg: Package, base_world: Any = None) -> Context:
    data = merge_world(pkg, base_world)
    try:
        world = World(copy.deepcopy(data), source=f"<{pkg.id} merged world>")
    except DefinitionError as e:
        raise PackageError(str(pkg.root), [Issue("world" + i.path[1:], i.message, i.severity) for i in e.issues])
    paths = [pkg.definition_path] + list(pkg.extra_definitions)
    issues = [Issue("npc" + i.path[1:], i.message, i.severity) for i in validate_definition(str(pkg.definition_path), world)]
    if any(i.severity == "error" for i in issues):
        ctx = Context(pkg, data, [], issues)
        raise PackageError(str(pkg.root), issues)
    defs = load_definitions([str(p) for p in paths], world)
    # primary first
    defs.sort(key=lambda d: (d["id"] != pkg.id, d["id"]))
    ctx = Context(pkg, data, defs, issues)
    ctx._world = world
    return ctx


@dataclass
class Timeline:
    meta: Dict[str, Any]
    rows: List[Dict[str, Any]]
    events: List[Dict[str, Any]]
    backend: str = "python"

    def for_npc(self, npc: str) -> List[Dict[str, Any]]:
        return [r for r in self.rows if r["npc"] == npc]

    def uses(self) -> List[Dict[str, Any]]:
        return [e for e in self.events if e["type"] == "use_object"]

    def blocked(self) -> List[Dict[str, Any]]:
        return [e for e in self.events if e["type"] == "blocked"]

    def digest(self) -> str:
        """sha256 of the canonical behaviour (rows + use events); equal digests = identical behaviour."""
        h = hashlib.sha256()
        for r in self.rows:
            h.update(json.dumps(r, sort_keys=True, separators=(",", ":")).encode())
        for e in self.uses():
            h.update(json.dumps([e["tick"], e["npc"], e["object"], e["action"]]).encode())
        return h.hexdigest()


def ticks_for(days: int, tick_minutes: int) -> int:
    return int(days * 1440 // tick_minutes)


def _row(tick: int, day: int, minute: int, b: NpcBrain, nearby: Sequence[str]) -> Dict[str, Any]:
    moving = b.travel_left > 0 or b.moved
    it = b.intent(list(nearby) if not moving else [])
    return {"tick": tick, "day": day, "minute": minute, "t": timeutil.fmt(day, minute), "npc": b.id,
            "location": b.location, "moving": bool(moving), "goal": b.goal or "", "doing": b.doing or "",
            "object": b.obj["id"] if b.obj is not None else "",
            "needs": {k: round(v, 4) for k, v in sorted(b.needs.items())}, "intent": it}


def run_python(ctx: Context, seed: int, days: int = 3, start: str = "D1 06:00", mode: str = "core",
               tick_minutes: Optional[int] = None, world: Optional[World] = None,
               defs: Optional[Sequence[Dict[str, Any]]] = None) -> Timeline:
    """Seeded multi-day run of the package's NPC(s) with the Python brain. Deterministic for (seed, mode)."""
    from agentic_npc import catalog
    world = world or ctx.new_world()
    defs = list(defs if defs is not None else ctx.defs)
    tm = int(tick_minutes or catalog.core()["tick_minutes"])
    day, minute = timeutil.parse_dtime(start)
    if minute % tm:
        raise ValueError(f"start minute must be a multiple of tick_minutes ({tm})")
    n_ticks = ticks_for(days, tm)
    world.reset_runtime()
    backend = TemplateBackend()
    reset_backend(backend)
    brains = {d["id"]: NpcBrain(d, world, seed=seed, mode=mode, tick_minutes=tm, dialogue=backend, start_day=day, start_minute=minute)
              for d in defs}
    order = sorted(brains)
    names = {d["id"]: d["identity"]["display_name"] for d in defs}
    for b in brains.values():
        b.names = names
        if mode == "core":
            b.rel = {}
    rows: List[Dict[str, Any]] = []
    events: List[Dict[str, Any]] = []
    for tick in range(n_ticks):
        presence: Dict[str, List[str]] = {}
        for i in order:
            if brains[i].travel_left == 0:
                presence.setdefault(brains[i].location, []).append(i)
        active = world.active_events(day, minute) if mode == "full" else []
        for i in order:
            for e in brains[i].tick(tick, day, minute, presence, active):
                if e["type"] in KEEP_EVENTS:
                    events.append({k: v for k, v in e.items() if k not in ("candidates", "needs", "plan", "entry")} | (
                        {"plan": [f"{s['action']}@{s['place']}" for s in e["plan"]]} if e["type"] == "decide" else {}))
        here: Dict[str, List[str]] = {}
        for i in order:
            if brains[i].travel_left == 0:
                here.setdefault(brains[i].location, []).append(i)
        for i in order:
            rows.append(_row(tick, day, minute, brains[i], here.get(brains[i].location, [])))
        if mode == "full":
            for i in order:
                for m in brains[i].outbox:
                    if m["to"] in brains:
                        brains[m["to"]].inbox.append(m)
                brains[i].outbox = []
        minute += tm
        if minute >= 1440:
            minute -= 1440
            day += 1
    meta = {"seed": seed, "mode": mode, "start": start, "days": days, "ticks": n_ticks, "tick_minutes": tm,
            "world": world.id, "start_weekday": world.start_weekday, "npcs": order, "backend": "python"}
    return Timeline(meta, rows, events, "python")
