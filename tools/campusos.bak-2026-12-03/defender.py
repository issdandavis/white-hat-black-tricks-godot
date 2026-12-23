"""Toy deterministic AI defender over FICTIONAL HarborNet telemetry only."""
from __future__ import annotations

from collections import deque
from typing import Deque, Dict, List, Optional

from .vfs import ExternalHostError, HarborNet

KINDS = ("ping", "port_scan", "login_attempt", "file_read", "file_write", "dns_lookup", "data_export")
WINDOW = 12
BURST_LIMIT = 8
ALERT_COOLDOWN = 5   # events per (src, pattern) before the same alert repeats

SEED_PATTERNS = {   # fictional, authored attack shapes
    "recon_then_login": ["ping", "port_scan", "login_attempt"],
    "grade_tamper": ["login_attempt", "file_write", "data_export"],
}


class Defender:
    def __init__(self, net: Optional[HarborNet] = None, seed: bool = True):
        self.net = net or HarborNet()
        self.patterns: Dict[str, List[str]] = dict(SEED_PATTERNS) if seed else {}
        self.windows: Dict[str, Deque[str]] = {}
        self.counter = 0
        self.last_alert: Dict[tuple, int] = {}
        self.alerts_emitted = 0

    # -- validation: fictional telemetry only --------------------------
    def _validate(self, ev: dict) -> dict:
        if not isinstance(ev, dict):
            raise ValueError("telemetry event must be an object")
        kind, src, host = ev.get("kind"), ev.get("src"), ev.get("host")
        if kind not in KINDS:
            raise ValueError(f"unknown telemetry kind '{kind}'")
        if not isinstance(src, str) or not (0 < len(src) <= 64) or not src.replace("_", "").replace("-", "").replace(".", "").isalnum():
            raise ValueError("bad src label")
        try:
            h = self.net.resolve(host).name
        except ExternalHostError as e:
            raise ValueError(f"telemetry rejected: {e}")
        return {"kind": kind, "src": src, "host": h}

    def learn(self, name: str, sequence: List[str]) -> dict:
        """Learn a new fictional attack pattern (a sequence of event kinds)."""
        if not isinstance(name, str) or not name.replace("_", "").isalnum() or len(name) > 40:
            raise ValueError("bad pattern name")
        if (not isinstance(sequence, list) or not 2 <= len(sequence) <= 8
                or any(k not in KINDS for k in sequence)):
            raise ValueError("pattern must be 2-8 known telemetry kinds")
        if len(self.patterns) >= 50 and name not in self.patterns:
            raise ValueError("too many patterns")
        self.patterns[name] = list(sequence)
        return {"pattern": name, "sequence": list(sequence)}

    def ingest(self, ev: dict) -> List[dict]:
        e = self._validate(ev)
        self.counter += 1
        w = self.windows.setdefault(e["src"], deque(maxlen=WINDOW))
        w.append(e["kind"])
        if len(self.windows) > 200:
            self.windows.pop(next(iter(self.windows)))
        alerts = []
        for name in sorted(self.patterns):
            pat = self.patterns[name]
            matched = self._prefix_match(list(w), pat)
            ratio = matched / len(pat)
            if matched >= 2 and ratio >= 0.6:
                key = (e["src"], name, matched)
                if self.counter - self.last_alert.get(key, -10**9) < ALERT_COOLDOWN:
                    continue
                self.last_alert[key] = self.counter
                alerts.append(self._alert(e, name, ratio, pat[matched] if matched < len(pat) else None, matched))
        if len(w) >= BURST_LIMIT and len(set(w)) <= 2:
            key = (e["src"], "burst", 0)
            if self.counter - self.last_alert.get(key, -10**9) >= ALERT_COOLDOWN:
                self.last_alert[key] = self.counter
                alerts.append(self._alert(e, "burst", 0.7, None, len(w)))
        self.alerts_emitted += len(alerts)
        return alerts

    @staticmethod
    def _prefix_match(window: List[str], pat: List[str]) -> int:
        i = 0
        for k in window:
            if i < len(pat) and k == pat[i]:
                i += 1
        return i

    @staticmethod
    def _alert(e, name, ratio, predicted, matched) -> dict:
        sev = "high" if ratio >= 1.0 else "medium"
        return {"type": "defender_alert", "pattern": name, "src": e["src"], "host": e["host"],
                "severity": sev, "score": round(ratio, 2), "matched_steps": matched,
                "predicted_next": predicted}

    def to_dict(self) -> dict:
        return {"patterns": self.patterns, "windows": {k: list(v) for k, v in self.windows.items()},
                "counter": self.counter,
                "last_alert": [[k[0], k[1], k[2], v] for k, v in self.last_alert.items()]}

    def load(self, d: dict) -> None:
        self.patterns = {}
        for n, seq in d["patterns"].items():
            self.learn(n, seq)
        self.windows = {k: deque([x for x in v if x in KINDS], maxlen=WINDOW) for k, v in d["windows"].items()}
        self.counter = int(d["counter"])
        self.last_alert = {(a, b, int(m)): int(c) for a, b, m, c in d["last_alert"]}
