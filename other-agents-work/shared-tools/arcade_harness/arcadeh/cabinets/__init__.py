"""Builtin reference cabinets (Python mirrors of arcade_lab cabinets, for offline CI and the vertical slice)."""
from __future__ import annotations

from types import ModuleType
from typing import Dict

from . import parry_pulse_ref

CABINETS: Dict[str, ModuleType] = {"parry_pulse_ref": parry_pulse_ref}
SIM_CLASSES = {"parry_pulse_ref": parry_pulse_ref.ParryPulseSim}


def get(cabinet_id: str) -> ModuleType:
    if cabinet_id not in CABINETS:
        raise KeyError(f"unknown builtin cabinet {cabinet_id!r} (have: {', '.join(sorted(CABINETS))})")
    return CABINETS[cabinet_id]


def new_sim(cabinet_id: str):
    get(cabinet_id)
    return SIM_CLASSES[cabinet_id]()
