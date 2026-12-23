"""Punch-up / punch-down faction reputation ledger.

Design rule (doc, 'Public cruelty and private kindness do not cancel'):
respect and notoriety are tracked on SEPARATE axes per faction. Nothing ever
subtracts one from the other, so there is deliberately no 'net' score.
"""
from __future__ import annotations

from typing import Dict, List

FACTIONS = (
    "service_staff",      # Service staff and townies
    "first_years",        # First-years and vulnerable students
    "prestige_cliques",   # Prestige cliques
    "faculty_tas",        # Faculty and TAs
    "security_admin",     # Campus security and admin
    "curiosity_club",     # The curiosity club
    "act2_unit",          # The Act II unit
)
FACTION_NAMES = {
    "service_staff": "Service staff and townies",
    "first_years": "First-years and vulnerable students",
    "prestige_cliques": "Prestige cliques",
    "faculty_tas": "Faculty and TAs",
    "security_admin": "Campus security and admin",
    "curiosity_club": "The curiosity club",
    "act2_unit": "The Act II unit",
}
UP, DOWN = "up", "down"
PUBLIC, PRIVATE = "public", "private"
NOTORIETY_BAD = 3.0      # at/above this the faction 'remembers an ugly name'
RESPECT_GOOD = 5.0
INFORMANT_RESPECT = 5.0
INFORMANT_MAX_NOTORIETY = 3.0   # strictly below


class ReputationLedger:
    def __init__(self) -> None:
        self.respect: Dict[str, float] = {f: 0.0 for f in FACTIONS}
        self.notoriety: Dict[str, float] = {f: 0.0 for f in FACTIONS}
        self.witnessed_down: Dict[str, int] = {f: 0 for f in FACTIONS}
        self.history: List[dict] = []

    def record(self, faction: str, direction: str, visibility: str = PRIVATE,
               magnitude: float = 1.0) -> dict:
        if faction not in FACTIONS:
            raise ValueError(f"unknown faction '{faction}'")
        if direction not in (UP, DOWN):
            raise ValueError("direction must be 'up' or 'down'")
        if visibility not in (PUBLIC, PRIVATE):
            raise ValueError("visibility must be 'public' or 'private'")
        if not isinstance(magnitude, (int, float)) or isinstance(magnitude, bool) or not 0 < magnitude <= 10:
            raise ValueError("magnitude must be in (0, 10]")
        weight = float(magnitude) * (2.0 if visibility == PUBLIC else 1.0)
        if direction == UP:
            self.respect[faction] += weight
        else:
            self.notoriety[faction] += weight
            if visibility == PUBLIC:
                self.witnessed_down[faction] += 1
        entry = {"faction": faction, "direction": direction, "visibility": visibility,
                 "magnitude": float(magnitude)}
        self.history.append(entry)
        del self.history[:-200]
        return self.standing(faction)

    def standing(self, faction: str) -> dict:
        r, n = self.respect[faction], self.notoriety[faction]
        if n >= NOTORIETY_BAD and r >= RESPECT_GOOD:
            label = "mixed"           # both are remembered
        elif n >= NOTORIETY_BAD:
            label = "ugly_name"
        elif r >= RESPECT_GOOD:
            label = "trusted"
        else:
            label = "unknown"
        return {"faction": faction, "name": FACTION_NAMES[faction], "respect": r,
                "notoriety": n, "label": label}

    def informant_payoff(self, faction: str = "service_staff") -> bool:
        """Act II informant tips: need respect AND a clean-enough name."""
        s = self.standing(faction)
        return s["respect"] >= INFORMANT_RESPECT and s["notoriety"] < INFORMANT_MAX_NOTORIETY

    def summary(self) -> List[dict]:
        return [self.standing(f) for f in FACTIONS]

    def to_dict(self) -> dict:
        return {"respect": dict(self.respect), "notoriety": dict(self.notoriety),
                "witnessed_down": dict(self.witnessed_down), "history": list(self.history)}

    @classmethod
    def from_dict(cls, d: dict) -> "ReputationLedger":
        led = cls()
        for f in FACTIONS:
            led.respect[f] = float(d.get("respect", {}).get(f, 0.0))
            led.notoriety[f] = float(d.get("notoriety", {}).get(f, 0.0))
            led.witnessed_down[f] = int(d.get("witnessed_down", {}).get(f, 0))
        led.history = list(d.get("history", []))[-200:]
        return led
