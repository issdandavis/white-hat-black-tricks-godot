"""One call that runs everything a package's spec asks for and returns a Report."""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from agentic_npc.errors import Issue

from . import DEFAULT_GAME_ROOT, __version__
from . import checks as C
from .package import PackageError, has_errors, load_package, validate_package
from .runner import Context, build_context, run_python


@dataclass
class Report:
    package: str
    checks: List[C.Check] = field(default_factory=list)
    issues: List[Issue] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)

    @property
    def failed(self) -> List[C.Check]:
        return [c for c in self.checks if not c.ok and not c.warn]

    @property
    def ok(self) -> bool:
        return not self.failed and not has_errors(self.issues)

    def counts(self) -> Dict[str, int]:
        return {"checks": len(self.checks), "passed": sum(1 for c in self.checks if c.ok), "failed": len(self.failed),
                "advisories": sum(1 for c in self.checks if c.warn)}

    def to_json(self) -> Dict[str, Any]:
        return {"harness_version": __version__, "package": self.package, "ok": self.ok, "counts": self.counts(), "meta": self.meta,
                "issues": [{"path": i.path, "message": i.message, "severity": i.severity} for i in self.issues],
                "checks": [c.as_dict() for c in self.checks]}

    def markdown(self) -> str:
        n = self.counts()
        lines = [f"# Character harness: {self.package}", "",
                 f"**{'PASS' if self.ok else 'FAIL'}**: {n['passed']}/{n['checks']} checks passed, {n['failed']} failed, {n['advisories']} advisories. "
                 f"Seeds {self.meta.get('seeds')}, {self.meta.get('days')} days, modes {self.meta.get('modes')}.", ""]
        for i in self.issues:
            lines.append(f"- package {i.severity}: `{i.path}`: {i.message}")
        groups: Dict[str, List[C.Check]] = {}
        for c in self.checks:
            groups.setdefault(c.group, []).append(c)
        for g, cs in groups.items():
            lines += ["", f"## {g}", "", "| | check | detail |", "|---|---|---|"]
            for c in cs:
                mark = "PASS" if c.ok and not c.warn else ("note" if c.warn else "FAIL")
                lines.append(f"| {mark} | {c.name} | {c.detail} |")
        return "\n".join(lines) + "\n"


def run_suite(path: Any, game_root: Optional[Path] = DEFAULT_GAME_ROOT, seeds: Optional[Sequence[int]] = None,
              days: Optional[int] = None, godot: bool = False, bridge: bool = True,
              other_packages: Sequence[Path] = (), godot_bin: Optional[str] = None, log=None) -> Report:
    t0 = time.time()
    rep = Report(str(path))
    gr = Path(game_root) if game_root else None
    rep.issues = validate_package(path, gr, other_packages=other_packages)
    rep.checks.append(C.Check("package.valid", not has_errors(rep.issues),
                              "layout, licences, names, world, definition and spec all valid" if not has_errors(rep.issues)
                              else "; ".join(i.message for i in rep.issues if i.severity == "error")[:300], "package"))
    if has_errors(rep.issues):
        return rep
    pkg = load_package(path)
    ctx = build_context(pkg)
    spec = pkg.spec
    seeds = list(seeds or spec.get("seeds", [1, 7, 42]))
    days = int(days or spec.get("days", 3))
    start = spec.get("start", "D1 06:00")
    modes = spec.get("modes", ["core"])
    rep.meta = {"seeds": seeds, "days": days, "modes": modes, "start": start, "world": ctx.world_data["id"], "npc": pkg.id}
    rep.checks += C.check_forged(ctx)
    timelines = {}
    for mode in modes:
        for s in seeds:
            tl = run_python(ctx, s, days, start, mode)
            timelines[(s, mode)] = tl
            rep.checks.append(C.check_no_player_targets(ctx, tl))
            rep.checks += C.check_routine(ctx, spec, tl)
            rep.checks += C.check_needs(ctx, spec, tl)
            rep.checks += C.check_objects(ctx, spec, tl)
        if spec.get("determinism", True):
            rep.checks += C.check_determinism(ctx, spec, seeds, days, start, mode)
    if bridge and spec.get("bridge"):
        from .bridge_checks import check_bridge
        rep.checks += check_bridge(ctx, spec, seeds[0], start)
    if godot and spec.get("godot", {}).get("parity", True):
        from .godot import check_godot
        rep.checks += check_godot(ctx, spec, days, start, timelines, godot_bin=godot_bin, log=log)
    rep.meta["seconds"] = round(time.time() - t0, 2)
    return rep
