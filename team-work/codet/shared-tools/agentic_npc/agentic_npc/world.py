"""Toy world: places with affordances/hours/positions plus timed events. Pure data + queries."""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from . import timeutil
from .errors import DefinitionError, Issue
from .jsonschema_lite import validate as schema_validate

DATA_DIR = Path(__file__).resolve().parent / "data"
WORLD_SCHEMA_PATH = DATA_DIR / "world.schema.json"
DEFAULT_WORLD_PATH = DATA_DIR / "worlds" / "harbor_end_slice.json"


def _load_json(src: Union[str, Path, Dict[str, Any]], what: str) -> (Dict[str, Any], str):
    if isinstance(src, dict):
        return copy.deepcopy(src), f"<{what} dict>"
    p = Path(src)
    if not p.is_file():
        raise DefinitionError(str(p), [Issue("$", f"{what} file not found")])
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f), str(p)
    except json.JSONDecodeError as e:
        raise DefinitionError(str(p), [Issue(f"line {e.lineno} col {e.colno}", f"invalid JSON: {e.msg}")]) from None


def validate_world_data(data: Any) -> List[Issue]:
    with open(WORLD_SCHEMA_PATH, encoding="utf-8") as f:
        schema = json.load(f)
    issues = schema_validate(data, schema)
    if issues:
        return issues
    ids = [p["id"] for p in data["places"]]
    # (place ids that are the player are already rejected by the schema's 'not' rule)
    for i, pid in enumerate(ids):
        if ids.index(pid) != i:
            issues.append(Issue(f"$.places[{i}].id", f"duplicate place id '{pid}'"))
    known = set(ids)
    for i, ev in enumerate(data.get("events", [])):
        try:
            a = timeutil.parse_dtime(ev["from"])
            b = timeutil.parse_dtime(ev["to"])
            if b <= a:
                issues.append(Issue(f"$.events[{i}]", f"'to' ({ev['to']}) must be after 'from' ({ev['from']})"))
        except ValueError as e:
            issues.append(Issue(f"$.events[{i}]", str(e)))
        for p in ev.get("places", []):
            if p not in known:
                issues.append(Issue(f"$.events[{i}].places", f"unknown place '{p}'"))
    for i, o in enumerate(data.get("objects", [])):
        if o["place"] not in known:
            issues.append(Issue(f"$.objects[{i}].place", f"unknown place '{o['place']}'"))
        oids = [x["id"] for x in data["objects"]]
        if oids.index(o["id"]) != i:
            issues.append(Issue(f"$.objects[{i}].id", f"duplicate object id '{o['id']}'"))
        if "hours" in o and o["hours"][0] == o["hours"][1]:
            issues.append(Issue(f"$.objects[{i}].hours", "hours open == close (use no hours for always open)", "warning"))
        for j, adv in enumerate(o["advertises"]):
            from .definition import _mentions_player
            if _mentions_player(adv["affordance"]):
                issues.append(Issue(f"$.objects[{i}].advertises[{j}].affordance", "an object cannot advertise the player (NPCs never follow Jules)"))
        if _mentions_player(o["id"]) or _mentions_player(o.get("engine_object", "")):
            issues.append(Issue(f"$.objects[{i}].id", "object ids may not name the player (NPCs never follow Jules)"))
    return issues


class World:
    def __init__(self, data: Dict[str, Any], source: str = "<world>"):
        issues = validate_world_data(data)
        if [i for i in issues if i.severity == "error"]:
            raise DefinitionError(source, issues)
        self.data = data
        self.source = source
        self.id: str = data["id"]
        self.start_weekday: str = data.get("start_weekday", "mon")
        self.places: Dict[str, Dict[str, Any]] = {}
        for p in data["places"]:
            q = dict(p)
            q.setdefault("indoor", False)
            q.setdefault("engine_spot", q["id"])
            q["_hours"] = [timeutil.parse_hhmm(h) for h in q["hours"]] if "hours" in q else None
            self.places[q["id"]] = q
        self.place_ids: List[str] = sorted(self.places)
        # smart objects: things that advertise affordances. Static data here, runtime state below.
        self.objects: Dict[str, Dict[str, Any]] = {}
        self._objs_at: Dict[str, List[str]] = {}
        self._affs: Dict[str, set] = {pid: set(p["affords"]) for pid, p in self.places.items()}
        for o in sorted(data.get("objects", []), key=lambda x: x["id"]):
            q = dict(o)
            q.setdefault("capacity", 1)
            q.setdefault("priority", 0.0)
            q["_hours"] = [timeutil.parse_hhmm(h) for h in q["hours"]] if "hours" in q else None
            self.objects[q["id"]] = q
            self._objs_at.setdefault(q["place"], []).append(q["id"])
            for adv in q["advertises"]:
                self._affs[q["place"]].add(adv["affordance"])
        self.reset_runtime()
        self.events: List[Dict[str, Any]] = []
        for e in data.get("events", []):
            q = dict(e)
            q["_from"] = timeutil.parse_dtime(e["from"])
            q["_to"] = timeutil.parse_dtime(e["to"])
            self.events.append(q)

    @classmethod
    def load(cls, src: Union[str, Path, Dict[str, Any], None] = None) -> "World":
        data, source = _load_json(DEFAULT_WORLD_PATH if src is None else src, "world")
        return cls(data, source)

    # ---- queries -----------------------------------------------------------------
    def has(self, pid: str) -> bool:
        return pid in self.places

    def engine_spot(self, pid: str) -> str:
        """The game marker for a place (engine_spot, defaulting to the place id)."""
        return str(self.places[pid].get("engine_spot", pid)) if pid in self.places else pid

    def affords(self, pid: str, affordance: str) -> bool:
        """Static: the place itself or any smart object at it offers this affordance (ignores hours/occupancy)."""
        return affordance in self._affs[pid]

    # ---- smart objects ---------------------------------------------------------
    def reset_runtime(self) -> None:
        """Forget who is using what (simulate() calls this so reruns are identical)."""
        self.now_day = 1
        self.occupants: Dict[str, set] = {oid: set() for oid in self.objects}
        self.uses: Dict[str, List[int]] = {}      # object id -> [day, count]

    def set_time(self, day: int) -> None:
        self.now_day = int(day)

    def objects_at(self, pid: str) -> List[Dict[str, Any]]:
        return [self.objects[i] for i in self._objs_at.get(pid, [])]

    def base_affords(self, pid: str, affordance: str) -> bool:
        return affordance in self.places[pid]["affords"]

    def object_only(self, pid: str, affordance: str) -> bool:
        """True when only smart objects (not the place) offer ``affordance`` here: objects gate the action."""
        return not self.base_affords(pid, affordance) and any(
            a["affordance"] == affordance for o in self.objects_at(pid) for a in o["advertises"])

    def uses_today(self, oid: str) -> int:
        u = self.uses.get(oid)
        return u[1] if u and u[0] == self.now_day else 0

    def object_free(self, o: Dict[str, Any], minute: int, npc_id: Optional[str] = None) -> bool:
        h = o["_hours"]
        if h is not None and not timeutil.in_window(minute, h[0], h[1]):
            return False
        cap = o.get("uses_per_day")
        if cap is not None and self.uses_today(o["id"]) >= int(cap):
            return False
        occ = self.occupants.get(o["id"], set())
        return len(occ - {npc_id}) < int(o["capacity"])

    def objects_offering(self, pid: str, affordance: str, minute: int, npc_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Free objects at ``pid`` advertising ``affordance``, best first (priority desc, id)."""
        out = [o for o in self.objects_at(pid) if any(a["affordance"] == affordance for a in o["advertises"])
               and self.object_free(o, minute, npc_id)]
        out.sort(key=lambda o: (-float(o["priority"]), o["id"]))
        return out

    def can_use(self, pid: str, affordance: str, minute: int, npc_id: Optional[str] = None) -> bool:
        """Planner query: usable right now? Base place affordances always are; object-only ones need a free object."""
        if self.base_affords(pid, affordance):
            return True
        return bool(self.objects_offering(pid, affordance, minute, npc_id))

    def claim(self, pid: str, affordance: str, minute: int, npc_id: str) -> Optional[Dict[str, Any]]:
        offers = self.objects_offering(pid, affordance, minute, npc_id)
        if not offers:
            return None
        o = offers[0]
        self.occupants[o["id"]].add(npc_id)
        u = self.uses.get(o["id"])
        if u and u[0] == self.now_day:
            u[1] += 1
        else:
            self.uses[o["id"]] = [self.now_day, 1]
        return o

    def release(self, oid: str, npc_id: str) -> None:
        if oid in self.occupants:
            self.occupants[oid].discard(npc_id)

    @staticmethod
    def advert(o: Dict[str, Any], affordance: str) -> Dict[str, Any]:
        for a in o["advertises"]:
            if a["affordance"] == affordance:
                return a
        return {}

    def is_private(self, pid: str) -> bool:
        return bool(self.places[pid].get("private", False))

    def is_open(self, pid: str, minute: int) -> bool:
        h = self.places[pid]["_hours"]
        return True if h is None else timeutil.in_window(minute, h[0], h[1])

    def distance(self, a: str, b: str) -> float:
        if a == b:
            return 0.0
        pa, pb = self.places[a]["pos"], self.places[b]["pos"]
        dx = float(pa[0]) - float(pb[0])
        dz = float(pa[1]) - float(pb[1])
        return math.sqrt(dx * dx + dz * dz)

    def travel_minutes(self, a: str, b: str, speed: float) -> float:
        return self.distance(a, b) / speed / 60.0

    def active_events(self, day: int, minute: int) -> List[Dict[str, Any]]:
        now = (day, minute)
        return [e for e in self.events if e["_from"] <= now < e["_to"]]

    def event_reaches(self, ev: Dict[str, Any], pid: Optional[str]) -> bool:
        if pid is None:
            return False
        if ev.get("places") and pid not in ev["places"]:
            return False
        if ev.get("outdoor_only") and self.places[pid]["indoor"]:
            return False
        return True
