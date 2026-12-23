"""Exceptions with clear, path-addressed messages."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Issue:
    """One validation problem. ``path`` is a JSON-pointer-ish location like ``$.needs.hunger.weight``."""

    path: str
    message: str
    severity: str = "error"  # "error" | "warning"

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"{self.severity}: {self.path}: {self.message}"


class NpcError(Exception):
    """Base error for agentic_npc."""


class DefinitionError(NpcError):
    """A definition or world failed validation. ``issues`` lists every problem found."""

    def __init__(self, source: str, issues: List[Issue]):
        self.source = source
        self.issues = list(issues)
        errs = [i for i in self.issues if i.severity == "error"]
        head = f"{source}: {len(errs)} validation error(s)"
        body = "\n".join(f"  - {i.path}: {i.message}" for i in errs[:25])
        more = "" if len(errs) <= 25 else f"\n  ... and {len(errs) - 25} more"
        super().__init__(f"{head}\n{body}{more}")


class GuardrailViolation(NpcError):
    """Raised if the runtime ever tries to target the player (house rule: NPCs never seek Jules)."""
