"""Headless simulation harness: N NPCs, one world, T ticks -> JSON event log (+ markdown via report.py)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from . import __version__, catalog, timeutil
from .brain import NpcBrain
from .definition import cross_check, definition_hash
from .dialogue import DialogueBackend, TemplateBackend, reset_backend

LOG_FORMAT = "agentic_npc.log/1"
MAX_TICKS = 100_000


def simulate(defs: Sequence[Dict[str, Any]], world, ticks: int = 144, seed: int = 0, mode: str = "full",
             start: str = "D1 06:00", tick_minutes: Optional[int] = None,
             dialogue: Optional[DialogueBackend] = None, keep_candidates: bool = True,
             record_intents: bool = False, gossip_enabled: bool = True) -> Dict[str, Any]:
    """Run the simulation and return the log dict. ``defs`` must already be loaded (load_definitions).
    record_intents=True adds "intents": [{tick, npc, intent}] (only when it changes) - the same intents the
    in-engine brain.tick() returns (go_to / talk_to / play / idle)."""
    if not defs:
        raise ValueError("need at least one NPC definition")
    if not isinstance(ticks, int) or not 1 <= ticks <= MAX_TICKS:
        raise ValueError(f"ticks must be an integer in 1..{MAX_TICKS}")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an integer")
    day, minute = timeutil.parse_dtime(start)
    tm = int(tick_minutes or catalog.core()["tick_minutes"])
    if not 1 <= tm <= 60 or 1440 % tm:
        raise ValueError("tick_minutes must divide 1440 and be 1..60 (e.g. 5, 10, 15, 30)")
    if minute % tm:
        raise ValueError(f"start minute must be a multiple of tick_minutes ({tm})")
    ids = [d["id"] for d in defs]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate NPC ids")
    backend = dialogue or TemplateBackend()
    reset_backend(backend)
    world.reset_runtime()      # smart-object occupancy / daily use counters start clean every run
    gossip_on = gossip_enabled and mode == "full"
    brains = {d["id"]: NpcBrain(d, world, seed=seed, mode=mode, tick_minutes=tm, dialogue=backend,
                                start_day=day, start_minute=minute) for d in defs}
    order = sorted(brains)
    names = {d["id"]: d["identity"]["display_name"] for d in defs}
    for b in brains.values():
        b.names = names
    if mode == "core":
        for b in brains.values():
            b.rel = {}
    events: List[Dict[str, Any]] = []
    intents: Optional[List[Dict[str, Any]]] = [] if record_intents else None
    last_intent: Dict[str, Any] = {}
    start_snap = {i: brains[i].snapshot() for i in order}
    for tick in range(ticks):
        presence: Dict[str, List[str]] = {}
        for i in order:
            b = brains[i]
            if b.travel_left == 0:
                presence.setdefault(b.location, []).append(i)
        active = world.active_events(day, minute) if mode == "full" else []
        for i in order:
            events.extend(brains[i].tick(tick, day, minute, presence, active))
        if intents is not None:
            here: Dict[str, List[str]] = {}
            for i in order:
                if brains[i].travel_left == 0:
                    here.setdefault(brains[i].location, []).append(i)
            for i in order:
                b = brains[i]
                it = b.intent(here.get(b.location, []) if b.travel_left == 0 else [])
                if last_intent.get(i) != it:
                    last_intent[i] = it
                    intents.append({"tick": tick, "npc": i, "intent": it})
        if mode == "full":
            for i in order:
                for m in brains[i].outbox:
                    if m["to"] in brains:
                        brains[m["to"]].inbox.append(m if gossip_on else {k: v for k, v in m.items() if k != "fact"})
                brains[i].outbox = []
        minute += tm
        if minute >= 1440:
            minute -= 1440
            day += 1
    if not keep_candidates:
        for e in events:
            e.pop("candidates", None)
    warnings = [str(i) for i in cross_check(list(defs))]
    return {
        "format": LOG_FORMAT,
        "meta": {"tool_version": __version__, "catalog_version": catalog.load_catalog()["catalog_version"],
                 "seed": seed, "mode": mode, "ticks": ticks, "tick_minutes": tm, "start": start,
                 "end": timeutil.fmt(day, minute), "world": world.id, "dialogue_backend": backend.name,
                 "warnings": warnings},
        "npcs": {d["id"]: {"display_name": d["identity"]["display_name"], "role": d["identity"]["role"],
                           "placeholder": d["identity"]["placeholder"], "hash": definition_hash(d),
                           "start": start_snap[d["id"]]} for d in sorted(defs, key=lambda d: d["id"])},
        "events": events,
        "final": {i: brains[i].snapshot() for i in order},
        **({"intents": intents} if intents is not None else {}),
    }
