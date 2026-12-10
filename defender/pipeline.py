"""Champion/candidate pipeline: train, gate on held-out data, log every candidate."""
from __future__ import annotations

from . import events, gate
from .nlms import train
from .receipts import Ledger


class Defender:
    def __init__(self, ledger: Ledger, heldout, precision_floor=0.6, dim=len(events.FEATURES)):
        self.ledger, self.heldout, self.floor = ledger, heldout, precision_floor
        self.champion = [0.0] * dim
        self.champ_metrics = gate.metrics(self.champion, heldout)
        e = ledger.append("baseline", self.champion, self.champ_metrics, "initial champion")
        self.champion_hash = e["hash"]

    def consider(self, candidate, label="candidate") -> dict:
        m = gate.metrics(candidate, self.heldout)
        ship, reason = gate.decide(m, self.champ_metrics, self.floor)
        e = self.ledger.append("promoted" if ship else "rejected", candidate, m,
                               f"{label}: {reason}", self.champion_hash)
        if ship:
            self.champion, self.champ_metrics, self.champion_hash = list(candidate), m, e["hash"]
        return e


def demo(seed=7) -> int:
    train_set = events.to_samples(events.generate(seed, 2000))
    held = events.generate(seed + 1, 1000)
    d = Defender(Ledger(), held)
    # Cold start: all-zero weights flag nothing (recall 0), so any candidate with precision >= floor ships.
    a = train([0.0] * 7, train_set, mu=0.5, epochs=3)
    print(d.consider(a, "nlms-3-epochs")["reason"])
    # A precision-only 'improvement': shift the bias so it flags almost nothing.
    b = list(a); b[-1] -= 1.2
    print(d.consider(b, "precision-only tweak")["reason"])
    print("ledger intact:", d.ledger.verify(), "entries:", len(d.ledger.entries))
    return 0
