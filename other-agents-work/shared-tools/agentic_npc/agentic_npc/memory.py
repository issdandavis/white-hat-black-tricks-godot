"""Short-term (ring buffer of recent percepts) and long-term (keyed facts with strength, importance, decay)."""
from __future__ import annotations

from collections import deque
from typing import Any, Deque, Dict, List, Optional, Tuple

STORE_THRESHOLD = 0.35   # percepts at or above this importance are written to long-term memory
FORGET_BELOW = 0.05      # facts weaker than this are forgotten
BONUS_SCALE = 0.25       # how strongly need-hinted memories bias goal scores
BONUS_CAP = 0.3


class ShortTermMemory:
    def __init__(self, capacity: int):
        self.items: Deque[Dict[str, Any]] = deque(maxlen=max(1, int(capacity)))

    def add(self, item: Dict[str, Any]) -> None:
        self.items.append(item)

    def recent(self, n: Optional[int] = None) -> List[Dict[str, Any]]:
        xs = list(self.items)
        return xs if n is None else xs[-n:]


class LongTermMemory:
    def __init__(self, capacity: int, decay: float):
        self.capacity = int(capacity)
        self.decay = float(decay)
        self.facts: Dict[str, Dict[str, Any]] = {}

    def seed(self, key: str, text: str, importance: float, need_hint: Optional[str] = None, tick: int = 0,
             shareable: bool = True, origin: Optional[str] = None) -> None:
        self.facts[key] = {"key": key, "text": text, "importance": float(importance), "strength": 1.0,
                           "count": 1, "need_hint": need_hint, "first_tick": tick, "last_tick": tick, "seeded": True,
                           "shareable": bool(shareable)}
        if origin is not None:
            self.facts[key]["origin"] = origin

    def reinforce(self, key: str, text: str, importance: float, need_hint: Optional[str], tick: int) -> Tuple[bool, List[str]]:
        """Add or strengthen a fact. Returns (is_new, evicted_keys)."""
        f = self.facts.get(key)
        if f is None:
            self.facts[key] = {"key": key, "text": text, "importance": float(importance), "strength": min(1.0, 0.4 + 0.6 * importance),
                               "count": 1, "need_hint": need_hint, "first_tick": tick, "last_tick": tick, "seeded": False}
            return True, self._evict()
        f["count"] += 1
        f["strength"] = min(1.0, f["strength"] + 0.3 * importance)
        f["importance"] = max(f["importance"], float(importance))
        f["last_tick"] = tick
        f["text"] = text
        return False, []

    def learn_gossip(self, p: Dict[str, Any], tick: int) -> tuple:
        """Store a fact heard in chat. Returns (status, evicted_keys); status is
        "learned" (new), "stronger" (replaced a weaker heard copy), "known" (already knew it) or "private"
        (listener holds this key as a shareable:false fact; never overwritten)."""
        key = p["key"]
        f = self.facts.get(key)
        meta = {"told_by": p["told_by"], "origin": p["origin"], "hops": int(p["hops"]),
                "confidence": float(p["confidence"]), "shareable": True}
        if f is not None:
            if not f.get("shareable", True):
                return "private", []
            if float(p["confidence"]) > float(f.get("confidence", 1.0)) + 1e-12:
                f.update(meta)
                f["last_tick"] = tick
                return "stronger", []
            return "known", []
        self.facts[key] = {"key": key, "text": p["text"], "importance": float(p["importance"]),
                           "strength": min(1.0, 0.4 + 0.6 * float(p["importance"])), "count": 1,
                           "need_hint": p.get("need_hint"), "first_tick": tick, "last_tick": tick, "seeded": False,
                           "heard": True, **meta}
        return "learned", self._evict()

    def _evict(self) -> List[str]:
        out = []
        while len(self.facts) > self.capacity:
            victims = [f for f in self.facts.values() if f["importance"] < 1.0] or list(self.facts.values())
            v = min(victims, key=lambda f: (f["strength"] * f["importance"], f["last_tick"], f["key"]))
            del self.facts[v["key"]]
            out.append(v["key"])
        return out

    def decay_tick(self) -> List[str]:
        """Apply one tick of decay; returns forgotten keys (sorted)."""
        gone = []
        for k in sorted(self.facts):
            f = self.facts[k]
            if f["importance"] >= 1.0:
                continue
            f["strength"] *= (1.0 - self.decay * (1.0 - f["importance"]))
            if f["strength"] < FORGET_BELOW:
                gone.append(k)
        for k in gone:
            del self.facts[k]
        return gone

    def need_bonus(self, need: str) -> float:
        s = sum(f["strength"] * f["importance"] for k, f in sorted(self.facts.items()) if f.get("need_hint") == need and not f.get("seeded"))
        return min(BONUS_CAP, s * BONUS_SCALE)

    def top(self, n: int = 5) -> List[Dict[str, Any]]:
        xs = sorted(self.facts.values(), key=lambda f: (-(f["strength"] * f["importance"]), f["key"]))
        return xs[:n]
