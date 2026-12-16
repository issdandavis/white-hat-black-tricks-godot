"""Which bot policy / sweeps / outcome mapping go with which cabinet id.

parry_pulse_ref - the builtin Python reference sim (offline CI).
parry_pulse     - arcade_lab's Godot cabinet, driven over the lab bridge or the game's AgentBridge.
Adding a cabinet = add a module with make_policy(profile, rng) [+ sweeps(), outcome(result, obs), VIEW, hud_truth(obs)].
"""
from __future__ import annotations

from types import ModuleType
from typing import Dict, Optional

from .cabinets import lab_parry_pulse, parry_pulse_ref

POLICIES: Dict[str, ModuleType] = {"parry_pulse_ref": parry_pulse_ref, "parry_pulse": lab_parry_pulse}


def get(cabinet_id: str) -> Optional[ModuleType]:
    return POLICIES.get(cabinet_id)
