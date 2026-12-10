"""Habits: NPC routines, relationships and boundaries (Mara fixture).

Hard invariant: an NPC's position is a pure function of the schedule and the
time. It takes no input about Jules, and there is no 'follow' / 'seek' action.
Time is absolute in-game minutes; day 0 is a Monday.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

MIN_DAY = 1440
INTERACTIONS = ("order", "conversation", "help_task", "linger")
TONES = ("kind", "teasing", "curt", "cruel")
FORBIDDEN_ACTIONS = ("follow", "seek", "stalk", "follow_off_shift", "visit_home")
RAPPORT_DELTA = {"kind": 1.0, "teasing": 0.5, "curt": 0.0}
WITHDRAWAL_MINUTES = 2 * MIN_DAY
CAUTION_MINUTES = MIN_DAY
ADAPTIVE_RAPPORT_FLOOR = 3.0
OPEN, CAUTION, WITHDRAWN = "open", "caution", "withdrawn"


@dataclass(frozen=True)
class Block:
    start: int          # minute of day (inclusive)
    end: int            # minute of day (exclusive)
    location: str
    activity: str


@dataclass(frozen=True)
class Schedule:
    id: str
    work_days: Tuple[int, ...]       # 0=Mon .. 6=Sun
    work_blocks: Tuple[Block, ...]   # applied on work days only
    off_location: str = "offsite"    # opaque: never resolvable to a place Jules can go

    def block_at(self, t: int) -> Optional[Block]:
        day, m = divmod(t, MIN_DAY)
        if day % 7 not in self.work_days:
            return None
        for b in self.work_blocks:
            if b.start <= m < b.end:
                return b
        return None

    def location_at(self, t: int) -> str:
        b = self.block_at(t)
        return b.location if b else self.off_location


MARA_SCHEDULE = Schedule(
    id="mara_union_counter_v1",
    work_days=(1, 2, 3, 4, 5),  # Tue-Sat, including close
    work_blocks=(
        Block(13 * 60, 21 * 60, "student_union_counter", "shift"),
        Block(21 * 60 + 20, 21 * 60 + 50, "last_bus", "commute"),
    ),
)


class NPC:
    """A Habits NPC. Schedule is authored and immutable (the AI cannot edit it)."""

    def __init__(self, npc_id: str, schedule: Schedule, home_location: str):
        self.id, self.schedule, self.home_location = npc_id, schedule, home_location
        self.rapport = 0.0
        self.visits = 0
        self.types_seen: set = set()
        self.boundary = OPEN
        self.withdrawn_until = 0
        self.caution_until = 0
        self.push_strikes = 0
        self.last_visit_shift: Optional[int] = None
        self.tone_vector = {t: 0 for t in TONES}
        self.memory: List[dict] = []
        self.break_active_ever = False

    # -- schedule (independent of Jules, by construction) --------------
    def position_at(self, t: int) -> str:
        return self.schedule.location_at(t)

    def on_shift(self, t: int) -> bool:
        b = self.schedule.block_at(t)
        return b is not None and b.activity == "shift"

    def shift_id(self, t: int) -> int:
        return t // MIN_DAY

    # -- boundary state machine ----------------------------------------
    def refresh(self, t: int) -> List[dict]:
        ev = []
        if self.boundary == WITHDRAWN and t >= self.withdrawn_until:
            self.boundary, self.caution_until = CAUTION, t + CAUTION_MINUTES
            ev.append({"type": "boundary_changed", "npc": self.id, "state": CAUTION, "t": t})
        if self.boundary == CAUTION and t >= self.caution_until:
            self.boundary, self.push_strikes = OPEN, 0
            ev.append({"type": "boundary_changed", "npc": self.id, "state": OPEN, "t": t})
        return ev

    def tier(self) -> str:
        if (self.visits >= 8 and self.rapport >= ADAPTIVE_RAPPORT_FLOOR
                and self.boundary == OPEN):
            return "adaptive"
        if self.visits >= 3 and len(self.types_seen) >= 2:
            return "familiar"
        return "scripted"

    def available_actions(self, t: int, jules_location: str) -> List[str]:
        """Only things Jules can do WHILE CO-LOCATED during her scheduled hours."""
        if jules_location != self.position_at(t) or self.position_at(t) == self.schedule.off_location:
            return []
        return list(INTERACTIONS)

    def interact(self, t: int, jules_location: str, kind: str, tone: str = "kind",
                 pushy: bool = False) -> dict:
        events = self.refresh(t)
        before_tier = self.tier()
        if kind in FORBIDDEN_ACTIONS or kind not in INTERACTIONS:
            return {"status": "unsupported_action", "npc": self.id, "events": events,
                    "reputation_effects": []}
        if tone not in TONES:
            return {"status": "bad_tone", "npc": self.id, "events": events, "reputation_effects": []}
        here = self.position_at(t)
        if here == self.schedule.off_location or jules_location != here:
            return {"status": "not_here", "npc": self.id, "events": events,
                    "reputation_effects": [], "location": here if here != self.schedule.off_location else None}
        effects: List[dict] = []
        res = {"status": "ok", "npc": self.id, "location": here, "events": events,
               "reputation_effects": effects, "counted": False}
        cruel = tone == "cruel"
        if cruel or pushy:
            self.break_active_ever = True
        if cruel:
            self._withdraw(t, events)
            self.rapport -= 3.0
            self.tone_vector["cruel"] += 1
            self._remember(t, kind, tone)
            effects.append({"faction": "service_staff", "direction": "down",
                            "visibility": "public" if kind == "linger" else "private", "magnitude": 1.0})
            res.update(status="withdrawn", refused=True)
        elif pushy:
            self.push_strikes += 1
            self.rapport -= 1.0
            if self.boundary == OPEN and self.push_strikes == 1:
                self.boundary, self.caution_until = CAUTION, t + CAUTION_MINUTES
                events.append({"type": "boundary_changed", "npc": self.id, "state": CAUTION, "t": t})
                res.update(status="boundary_set", refused=True)
            else:
                self._withdraw(t, events)
                res.update(status="withdrawn", refused=True)
            effects.append({"faction": "service_staff", "direction": "down", "visibility": "private", "magnitude": 0.5})
            self._remember(t, kind, "pushy")
        elif self.boundary == WITHDRAWN:
            res.update(status="refused", refused=True)     # still at her counter, just not for him
        else:
            sid = self.shift_id(t)
            shift = self.on_shift(t) or self.schedule.block_at(t).activity == "commute"
            self.tone_vector[tone] += 1
            self.rapport += RAPPORT_DELTA[tone]
            self._remember(t, kind, tone)
            if shift and self.last_visit_shift != sid:
                self.last_visit_shift = sid
                self.visits += 1
                self.types_seen.add(kind)
                res["counted"] = True
                events.append({"type": "visit_counted", "npc": self.id, "visits": self.visits, "kind": kind})
            if tone in ("kind", "teasing"):
                effects.append({"faction": "service_staff", "direction": "up", "visibility": "private", "magnitude": 0.5})
        res["tier"] = self.tier()
        res["boundary"] = self.boundary
        if res["tier"] != before_tier:
            events.append({"type": "tier_changed", "npc": self.id, "tier": res["tier"]})
        return res

    def _withdraw(self, t: int, events: List[dict]) -> None:
        self.boundary = WITHDRAWN
        self.withdrawn_until = t + WITHDRAWAL_MINUTES
        events.append({"type": "boundary_changed", "npc": self.id, "state": WITHDRAWN,
                       "until": self.withdrawn_until, "t": t})

    def _remember(self, t: int, kind: str, tone: str) -> None:
        self.memory.append({"t": t, "kind": kind, "tone": tone})
        del self.memory[:-5]

    # -- persistence ---------------------------------------------------
    def to_dict(self) -> dict:
        return {"id": self.id, "rapport": self.rapport, "visits": self.visits,
                "types_seen": sorted(self.types_seen), "boundary": self.boundary,
                "withdrawn_until": self.withdrawn_until, "caution_until": self.caution_until,
                "push_strikes": self.push_strikes, "last_visit_shift": self.last_visit_shift,
                "tone_vector": dict(self.tone_vector), "memory": list(self.memory),
                "schedule_id": self.schedule.id}

    def load(self, d: dict) -> None:
        if d.get("schedule_id") != self.schedule.id:
            raise ValueError("schedule id mismatch (schedules are authored, not saved)")
        self.rapport = float(d["rapport"]); self.visits = int(d["visits"])
        self.types_seen = {x for x in d["types_seen"] if x in INTERACTIONS}
        if d["boundary"] not in (OPEN, CAUTION, WITHDRAWN):
            raise ValueError("bad boundary")
        self.boundary = d["boundary"]
        self.withdrawn_until = int(d["withdrawn_until"]); self.caution_until = int(d["caution_until"])
        self.push_strikes = int(d["push_strikes"]); self.last_visit_shift = d["last_visit_shift"]
        self.tone_vector = {t: int(d["tone_vector"].get(t, 0)) for t in TONES}
        self.memory = list(d["memory"])[-5:]


def make_mara() -> NPC:
    return NPC("mara", MARA_SCHEDULE, home_location="offsite")
