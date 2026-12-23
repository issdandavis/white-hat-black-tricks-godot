"""Run a package's NPC in HEADLESS GODOT (the in-engine GDScript brain) and compare it with the Python run.

Uses /workspace/shared-tools/godot_headless for the command line, timeout (kills the process group) and marker parsing.
Needs no display: scripts run with `--headless --script`. Works on a throwaway project in /tmp (the game is never touched).
Skips (advisory, not a failure) when Godot is missing or another Godot process is running, unless ``force``.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from agentic_npc import catalog
from agentic_npc.catalog import CATALOG_PATH

from . import DEFAULT_GODOT_ADDON, SHARED_TOOLS, TOOL_DIR
from . import checks as C
from .checks import Check, _ok
from .runner import Context, Timeline, run_python, ticks_for

sys.path.insert(0, str(SHARED_TOOLS / "godot_headless"))
import godot_headless as gh  # noqa: E402

GD_SCRIPT = TOOL_DIR / "godot" / "char_run.gd"


def godot_busy() -> str:
    """Names of other running Godot processes (empty = free). Mirrors tools/agentic_npc_godot/run_godot_tests.sh."""
    try:
        out = subprocess.run(["pgrep", "-a", "godot"], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return ""
    mine = str(os.getpid())
    return "\n".join(l for l in out.splitlines() if l.strip() and mine not in l.split()[:1])


def make_project(tmp: Path, addon_root: Path = DEFAULT_GODOT_ADDON) -> Path:
    src = Path(addon_root) / "addons" / "agentic_npc"
    if not src.is_dir():
        raise FileNotFoundError(f"GDScript brain not found: {src}")
    (tmp / "addons").mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, tmp / "addons" / "agentic_npc", dirs_exist_ok=True)
    shutil.copy(GD_SCRIPT, tmp / "char_run.gd")
    (tmp / "project.godot").write_text('config_version=5\n\n[application]\nconfig/name="character_harness"\n', encoding="utf-8")
    return tmp


def run_godot(ctx: Context, seed: int, days: int, start: str, godot_bin: Optional[str] = None, timeout: float = 300.0,
              addon_root: Path = DEFAULT_GODOT_ADDON, workdir: Optional[Path] = None, forged: bool = True) -> Dict[str, Any]:
    """Returns the parsed GDScript output (rows/events/...) plus {"_log": text, "_seconds": s}. Raises RuntimeError on failure."""
    from agentic_npc.definition import normalize
    godot = gh.resolve_godot(godot_bin)
    own = workdir is None
    tmp = Path(workdir or tempfile.mkdtemp(prefix="charharness_godot_"))
    try:
        make_project(tmp, addon_root)
        (tmp / "data").mkdir(exist_ok=True)
        paths = []
        for d in ctx.defs:
            p = tmp / "data" / f"{d['id']}.json"
            p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
            paths.append(str(p))
        (tmp / "data" / "world.json").write_text(json.dumps(ctx.world_data), encoding="utf-8")
        shutil.copy(CATALOG_PATH, tmp / "data" / "catalog.json")
        if forged:
            fd = tmp / "forged"
            fd.mkdir(exist_ok=True)
            for n, (label, d) in enumerate(C.forged_definition_cases(ctx.pkg.definition)):
                try:
                    d = normalize(d)
                except Exception:
                    pass
                (fd / f"f{n}.json").write_text(json.dumps(d), encoding="utf-8")
        out = tmp / "out.json"
        tm = int(catalog.core()["tick_minutes"])
        gargs = ["--catalog", str(tmp / "data/catalog.json"), "--world", str(tmp / "data/world.json"), "--defs", ",".join(paths),
                 "--seed", str(seed), "--ticks", str(ticks_for(days, tm)), "--start", start, "--out", str(out)]
        if forged:
            gargs += ["--forged", str(tmp / "forged")]
        cmd = gh.build_run_command(godot, tmp, None, headless=True, engine_args=["--script", "res://char_run.gd"], game_args=gargs)
        res = gh.run_with_timeout(cmd, timeout)
        log = res["output"]
        recs = gh.parse_markers(log, ["CHARHARNESS_GODOT"])
        ok = res["returncode"] == 0 and any("CHARHARNESS_GODOT OK" in r["line"] for r in recs) and out.is_file()
        if not ok:
            raise RuntimeError(f"godot run failed (rc={res['returncode']}, timed_out={res['timed_out']}):\n" + "\n".join(log.splitlines()[-25:]))
        data = json.loads(out.read_text(encoding="utf-8"))
        data["_log"], data["_seconds"] = log, res["seconds"]
        return data
    finally:
        if own:
            shutil.rmtree(tmp, ignore_errors=True)


def to_timeline(data: Dict[str, Any], py: Timeline) -> Timeline:
    meta = dict(py.meta)
    meta.update({"backend": "godot", "seed": data["seed"], "ticks": data["ticks"]})
    return Timeline(meta, data["rows"], data["events"], "godot")


def compare(py: Timeline, gd: Timeline, tol: float = 0.003) -> List[str]:
    """Differences between the Python and GDScript runs (empty = parity)."""
    diffs: List[str] = []
    if len(py.rows) != len(gd.rows):
        return [f"row count python {len(py.rows)} vs godot {len(gd.rows)}"]
    for a, b in zip(py.rows, gd.rows):
        for k in ("npc", "location", "moving", "goal", "doing", "object"):
            if a[k] != b[k]:
                diffs.append(f"{a['t']} {a['npc']}.{k}: python {a[k]!r} vs godot {b[k]!r}")
        if json.dumps(a["intent"], sort_keys=True) != json.dumps(b["intent"], sort_keys=True):
            diffs.append(f"{a['t']} {a['npc']}.intent: python {a['intent']} vs godot {b['intent']}")
        for n, v in a["needs"].items():
            if abs(v - b["needs"].get(n, 1e9)) > tol:
                diffs.append(f"{a['t']} {a['npc']}.needs.{n}: python {v} vs godot {b['needs'].get(n)}")
        if len(diffs) >= 8:
            break
    pu = [(e["tick"], e["npc"], e["object"], e["action"]) for e in py.uses()]
    gu = [(e["tick"], e["npc"], e["object"], e["action"]) for e in gd.uses()]
    if pu != gu:
        diffs.append(f"object uses differ: python {len(pu)} vs godot {len(gu)}; first diff {next(((x, y) for x, y in zip(pu, gu) if x != y), None)}")
    return diffs


def check_godot(ctx: Context, spec: Dict[str, Any], days: int, start: str, timelines: Dict[Any, Timeline],
                godot_bin: Optional[str] = None, force: bool = False, log=None) -> List[Check]:
    out: List[Check] = []
    try:
        godot = gh.resolve_godot(godot_bin)
    except Exception as e:      # noqa: BLE001
        return [_ok("godot", "godot.available", True, f"skipped: {e}", warn=True)]
    busy = "" if force else godot_busy()
    if busy:
        return [_ok("godot", "godot.available", True, f"skipped: another Godot process is running ({busy.splitlines()[0][:80]}); rerun when it is idle", warn=True)]
    seeds = spec.get("godot", {}).get("seeds") or [spec.get("seeds", [1])[0]]
    for s in seeds:
        py = timelines.get((s, "core")) or run_python(ctx, s, days, start, "core")
        try:
            data = run_godot(ctx, s, days, start, godot_bin)
        except Exception as e:      # noqa: BLE001
            out.append(_ok("godot", f"godot.run seed {s}", False, str(e)[:600]))
            continue
        if log:
            log(data["_log"])
        gd = to_timeline(data, py)
        out.append(_ok("godot", f"godot.run seed {s}", True, f"{len(gd.rows)} rows in {data['_seconds']}s (headless, GDScript brain)"))
        diffs = compare(py, gd)
        out.append(_ok("godot", f"godot.parity_with_python seed {s}", not diffs,
                       f"all {len(py.rows)} ticks identical (place, goal, action, object, intent, needs)" if not diffs else "; ".join(diffs[:3])))
        probs = data["definition_problems"]
        out.append(_ok("godot", f"godot.validator_accepts_definition seed {s}", all(v == "" for v in probs.values()), str(probs)))
        fp = data["forged_problems"]
        accepted = [k for k, v in fp.items() if v == ""]
        out.append(_ok("godot", f"godot.validator_rejects_forged_definitions seed {s}", bool(fp) and not accepted,
                       f"{len(fp)} forged definitions rejected by GDScript check_definition" if not accepted else f"accepted by GDScript: {accepted}"))
        out.append(_ok("godot", f"godot.guardrail_trips seed {s}", data["guardrail_trips"] == 0, f"{data['guardrail_trips']} intents replaced by idle"))
        # the same assertions, on the GDScript timeline
        out.append(C.check_no_player_targets(ctx, gd))
        for chk in C.check_routine(ctx, spec, gd) + C.check_needs(ctx, spec, gd) + C.check_objects(ctx, spec, gd):
            chk.name = "[godot] " + chk.name
            chk.group = "godot"
            out.append(chk)
    return out
