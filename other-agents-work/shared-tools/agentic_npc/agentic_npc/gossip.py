"""Gossip pass (full mode): chat messages carry one shareable fact; listeners remember who told them.

Rules (first pass, Dec 16 2026):
  * When a chat action starts, the speaker picks ONE fact from its long-term memory with ``shareable`` true
    (default true). The pick uses a dedicated seeded stream (seed, speaker, "gossip", tick, listener), so the
    decision and dialogue RNG streams are untouched and runs stay deterministic.
  * The listener stores it as a memory with ``told_by`` (the speaker), ``origin`` (the first NPC that knew it),
    ``hops`` (speaker hops + 1; the original holder is 0) and ``confidence`` (speaker confidence * GOSSIP_FADE).
  * A fact stops spreading when its hops reach GOSSIP_MAX_HOPS or when the copy a listener would get would have
    confidence below GOSSIP_FADE_FLOOR.
  * ``shareable: false`` facts (e.g. Mara's ``grandpa_bus``) are never picked, and are also refused on receipt.
  * A listener that already knows the key keeps its copy unless the incoming one is stronger (higher confidence).
  * Old memories without gossip fields read as hops 0, confidence 1.0, origin = the holder.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .rng import XorShift32

GOSSIP_FADE = 0.6         # confidence multiplier per retelling
GOSSIP_FADE_FLOOR = 0.2   # a copy weaker than this is not passed on
GOSSIP_MAX_HOPS = 3       # a fact held at this hop count is not retold


def hops_of(f: Dict[str, Any]) -> int:
    return int(f.get("hops", 0))


def confidence_of(f: Dict[str, Any]) -> float:
    return float(f.get("confidence", 1.0))


def origin_of(f: Dict[str, Any], holder: str) -> str:
    return str(f.get("origin") or holder)


def shareable(f: Dict[str, Any]) -> bool:
    return bool(f.get("shareable", True))


def can_retell(f: Dict[str, Any]) -> bool:
    """True if this memory may be passed on in a chat."""
    if not shareable(f):
        return False
    if hops_of(f) >= GOSSIP_MAX_HOPS:
        return False
    return confidence_of(f) * GOSSIP_FADE >= GOSSIP_FADE_FLOOR - 1e-12


def candidates(facts: Dict[str, Dict[str, Any]], listener: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retellable facts, sorted by key. Skips facts the speaker itself heard from the listener."""
    out = []
    for k in sorted(facts):
        f = facts[k]
        if not can_retell(f):
            continue
        if listener is not None and f.get("told_by") == listener:
            continue
        out.append(f)
    return out


def pick_fact(facts: Dict[str, Dict[str, Any]], seed: int, speaker: str, listener: str, tick: int) -> Optional[Dict[str, Any]]:
    cands = candidates(facts, listener)
    if not cands:
        return None
    rng = XorShift32.for_stream(seed, speaker, "gossip", str(int(tick)), listener)
    return cands[rng.choice_index(len(cands))]


def make_packet(f: Dict[str, Any], speaker: str) -> Dict[str, Any]:
    """The fact as it travels in the chat message."""
    return {"key": f["key"], "text": f["text"], "importance": float(f["importance"]),
            "need_hint": f.get("need_hint"), "shareable": True,
            "told_by": speaker, "origin": origin_of(f, speaker),
            "hops": hops_of(f) + 1, "confidence": round(confidence_of(f) * GOSSIP_FADE, 6)}


def valid_packet(p: Any) -> bool:
    return (isinstance(p, dict) and isinstance(p.get("key"), str) and bool(p.get("shareable", True))
            and int(p.get("hops", 1)) >= 1 and float(p.get("confidence", 0.0)) >= GOSSIP_FADE_FLOOR - 1e-12)
