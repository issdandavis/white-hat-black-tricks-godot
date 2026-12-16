"""Load skate_scan_thresholds.yaml (PyYAML if present, else a flat `key: value` reader)."""
from __future__ import annotations

import os
import re
from typing import Dict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_PATH = os.path.join(HERE, "skate_scan_thresholds.yaml")


def _flat_parse(text: str) -> Dict[str, float]:
    out = {}
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        m = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(.+)$", line)
        if not m:
            raise ValueError("bad thresholds line: %r" % line)
        out[m.group(1)] = float(m.group(2))
    return out


def load(path: str = None) -> Dict[str, float]:
    path = path or DEFAULT_PATH
    with open(path, encoding="utf-8") as f:
        text = f.read()
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(text) or {}
    except ImportError:
        data = _flat_parse(text)
    if not isinstance(data, dict):
        raise ValueError("thresholds file must be a mapping: %s" % path)
    return {k: float(v) for k, v in data.items()}
