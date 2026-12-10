"""Additive, hash-chained checkpoint ledger. Every candidate is kept: promoted or rejected."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def _h(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


class Ledger:
    def __init__(self, path: str | None = None):
        self.path = Path(path) if path else None
        self.entries: list[dict] = []
        if self.path and self.path.exists():
            self.entries = [json.loads(l) for l in self.path.read_text().splitlines() if l.strip()]

    def append(self, status: str, weights, metrics: dict, reason: str, champion_hash=None) -> dict:
        e = {"index": len(self.entries), "status": status, "weights": [round(v, 10) for v in weights],
             "metrics": metrics, "reason": reason, "champion_hash": champion_hash,
             "parent_hash": self.entries[-1]["hash"] if self.entries else None}
        e["hash"] = _h(e)
        self.entries.append(e)
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "a") as f:  # append-only
                f.write(json.dumps(e, sort_keys=True) + "\n")
        return e

    def verify(self) -> bool:
        prev = None
        for i, e in enumerate(self.entries):
            if e["index"] != i or e["parent_hash"] != prev or e["hash"] != _h(e):
                return False
            prev = e["hash"]
        return True
