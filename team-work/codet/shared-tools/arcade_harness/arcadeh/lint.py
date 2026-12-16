"""Static lint (spec 3.6 step 3): defence in depth, not a sandbox."""
from __future__ import annotations

import inspect
import json
import re
from pathlib import Path
from typing import Any, Dict, List

from . import cabinets
from .sim import validate_manifest

GD_FORBIDDEN = ["OS.", "FileAccess", "DirAccess", "HTTPRequest", "HTTPClient", "Time.", "JavaScriptBridge", "ClassDB.instantiate",
                "StreamPeerTCP", "PacketPeerUDP", "TCPServer", "Engine.get_singleton", "Expression.new"]
PY_FORBIDDEN = [r"^\s*import\s+(time|os|socket|subprocess|urllib|requests)\b", r"^\s*from\s+(time|os|socket|subprocess|urllib)\b",
                r"\bopen\(", r"\brandom\.(random|randint|uniform|choice|gauss|seed)\(", r"\bdatetime\.", r"\btime\.time\("]


def _strip_gd_comments(src: str) -> str:
    out = []
    for line in src.splitlines():
        s = re.sub(r'"(?:[^"\\]|\\.)*"', '""', line) if "#" in line else line
        i = s.find("#")
        out.append(line[:i] if i >= 0 else line)
    return "\n".join(out)


def lint_cabinet_dir(path: Path) -> Dict[str, List[str]]:
    """Lint an arcade_lab cabinet folder: cabinet.json + sim.gd + view.tscn + README.md."""
    path = Path(path)
    errs: List[str] = []
    warns: List[str] = []
    if not path.is_dir():
        return {"errors": [f"not a cabinet folder: {path}"], "warnings": []}
    man_p = path / "cabinet.json"
    man: Any = None
    if not man_p.is_file():
        errs.append("missing cabinet.json")
    else:
        try:
            man = json.loads(man_p.read_text())
            errs += [f"cabinet.json: {e}" for e in validate_manifest(man)]
            if isinstance(man, dict) and man.get("id") and man["id"] != path.name:
                warns.append(f"cabinet.json id {man['id']!r} differs from folder name {path.name!r}")
        except ValueError as e:
            errs.append(f"cabinet.json is not JSON: {e}")
    sim = path / "sim.gd"
    if not sim.is_file():
        errs.append("missing sim.gd")
    else:
        src = _strip_gd_comments(sim.read_text(errors="replace"))
        if not re.search(r"^\s*extends\s+ArcadeSim\b", src, re.M):
            errs.append("sim.gd must 'extends ArcadeSim'")
        for tok in GD_FORBIDDEN:
            if tok in src:
                errs.append(f"sim.gd uses forbidden identifier {tok!r}")
        for m in re.finditer(r'(?:pre)?load\(\s*"(res://[^"]+)"', src):
            if f"/{path.name}/" not in m.group(1) and "/arcade_sim" not in m.group(1):
                errs.append(f"sim.gd loads outside its cabinet folder: {m.group(1)}")
        if re.search(r"(?<![\w.])(randi|randf|randi_range|randf_range|randfn|randomize)\(", src):
            errs.append("sim.gd uses the global RNG (randi/randf/randomize); use the sim's seeded RandomNumberGenerator")
    for f in ("view.tscn", "README.md"):
        if not (path / f).is_file():
            warns.append(f"missing {f}")
    return {"errors": errs, "warnings": warns}


def lint_builtin(cabinet_id: str) -> Dict[str, List[str]]:
    mod = cabinets.get(cabinet_id)
    errs = [f"manifest: {e}" for e in validate_manifest(mod.MANIFEST)]
    src = inspect.getsource(mod)
    for pat in PY_FORBIDDEN:
        for m in re.finditer(pat, src, re.M):
            errs.append(f"{cabinet_id}.py uses forbidden pattern {m.group(0).strip()!r}")
    return {"errors": errs, "warnings": []}


def lint_manifest(man: Any, remote: bool = False) -> Dict[str, List[str]]:
    """remote=True: a bridge's arcade_list entry (a manifest summary): only id/inputs/tick_hz are required;
    the rest become warnings (pass --cabinet-dir to lint the real cabinet folder)."""
    errs = validate_manifest(man)
    if not remote:
        return {"errors": [f"manifest: {e}" for e in errs], "warnings": []}
    hard = [e for e in errs if any(k in e for k in ("id", "inputs", "tick_hz", "not a JSON object"))]
    soft = [e for e in errs if e not in hard]
    return {"errors": [f"manifest: {e}" for e in hard],
            "warnings": [f"bridge manifest summary: {e} (lint the cabinet folder with --cabinet-dir)" for e in soft]}
