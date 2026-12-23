"""One full lab iteration: P0 contract -> ladder (P1) -> sweeps (P2) -> capture + rubric (P3) -> P4 -> P5 -> report."""
from __future__ import annotations

import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import REPORT_SCHEMA, __version__, cabinets
from . import gates as G
from .capture import capture
from .ladder import SimSpec, determinism_trace, manifest_for, run_ladder, run_sweeps
from .lint import lint_builtin, lint_cabinet_dir, lint_manifest
from .report import write
from .rubric import evaluate
from .seeds import canonical_hash

TOOL_DIR = Path(__file__).resolve().parents[1]


def sim_cli_args(spec: SimSpec) -> List[str]:
    if spec.kind == "stdio":
        return ["--sim-cmd", shlex.join(list(spec.cmd))]
    if spec.kind == "bridge":
        out = ["--bridge-port", str(spec.port)]
        if spec.launch:
            out += ["--bridge-launch", shlex.join(list(spec.launch))]
        return out
    return []


def fresh_process_hashes(spec: SimSpec, seed: int, tuning: Dict[str, Any], n: int = 3, ticks: int = 600) -> Dict[str, Any]:
    hashes, errors = [], []
    for _ in range(n):
        cmd = [sys.executable, str(TOOL_DIR / "arcade_harness.py"), "hash", "--cabinet", spec.cabinet, "--seed", str(seed),
               "--ticks", str(ticks), "--tuning-json", json.dumps(tuning), *sim_cli_args(spec)]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if p.returncode != 0:
                errors.append((p.stderr or p.stdout).strip()[-300:])
                continue
            d = json.loads(p.stdout.strip().splitlines()[-1])
            hashes.append(d["rolling"] + ":" + d["state_hash"])
        except (subprocess.TimeoutExpired, ValueError, KeyError, IndexError) as e:
            errors.append(f"{type(e).__name__}: {e}")
    return {"n": n, "hashes": [h[:16] for h in hashes], "identical": len(hashes) == n and len(set(hashes)) == 1, "errors": errors}


def run_all(spec: SimSpec, *, seed: int, episodes: int, out_dir: Path, tuning: Optional[Dict[str, Any]] = None,
            view: Optional[Dict[str, Any]] = None, sweep_episodes: int = 60, do_sweeps: bool = True,
            vision=None, rubric_cfg: Optional[Dict[str, Any]] = None, frames_dir: Optional[Path] = None, do_capture: bool = True,
            fresh_processes: int = 3, baseline: Optional[Dict[str, Any]] = None, human: Optional[Path] = None,
            strict: bool = False, jobs: int = 1, cabinet_dir: Optional[Path] = None, run_id: Optional[str] = None,
            reproduce: str = "", capture_bot: str = "PRO", capture_spec: Optional[SimSpec] = None) -> Dict[str, Any]:
    tuning = dict(tuning or {})
    manifest = manifest_for(spec)
    config = {"sim": spec.public(), "seed": seed, "episodes": episodes, "tuning": tuning, "view": view or {},
              "sweep_episodes": sweep_episodes if do_sweeps else 0, "harness": __version__}
    run_id = run_id or f"{spec.cabinet}-s{seed}-{canonical_hash(config)[:8]}"
    out_dir = Path(out_dir)
    # ---- P0 contract
    lint = lint_cabinet_dir(cabinet_dir) if cabinet_dir else (lint_builtin(spec.cabinet) if spec.kind == "builtin" else lint_manifest(manifest, remote=True))
    d1, d2 = determinism_trace(spec, seed, 600, tuning), determinism_trace(spec, seed, 600, tuning)
    contract: Dict[str, Any] = {"lint": lint, "determinism": {"in_process_identical": d1 == d2,
                                                             "hashes": [d1["state_hash"][:16], d2["state_hash"][:16]]}}
    if fresh_processes > 0:
        contract["determinism"]["fresh_processes"] = fresh_process_hashes(spec, seed, tuning, fresh_processes)
    # ---- P1 ladder, P2 sweeps
    ladder = run_ladder(spec, seed, episodes, tuning=tuning, jobs=jobs)
    sweeps = []
    if do_sweeps:
        from . import policies
        mod = policies.get(spec.cabinet)
        sw_def = mod.sweeps() if mod is not None and hasattr(mod, "sweeps") else []
        sweeps = run_sweeps(spec, seed, sweep_episodes, sw_def, base_tuning=tuning, jobs=jobs)
    # ---- P3 frames + rubric
    rubric = None
    frames_rel = None
    if frames_dir is not None:
        rubric = evaluate(Path(frames_dir), vision, rubric_cfg)
        frames_rel = str(frames_dir)
    elif do_capture and spec.cabinet in cabinets.CABINETS:
        capture(spec, seed, out_dir, tuning=tuning, view=view, bot=capture_bot)
        rubric = evaluate(out_dir, vision, rubric_cfg)
        frames_rel = "."
    elif do_capture and capture_spec is not None:
        from .capture import capture_bridge
        capture_bridge(capture_spec, seed, out_dir, tuning=tuning, bot=capture_bot)
        rubric = evaluate(out_dir, vision, rubric_cfg)
        frames_rel = "."
    # ---- gates
    findings = G.p0(contract, ladder) + G.p1(ladder, baseline) + G.p2(ladder, sweeps) + G.p3(rubric)
    h = G.p4(human if human else (out_dir / "human.md"))
    findings += h["findings"]
    upstream_ok = all(G.gate_status(findings, g) != "fail" for g in ("P0", "P1", "P2", "P3")) and rubric is not None
    seed_set = {"seed": seed, "episodes": episodes, "rule": "derive_seed(seed, 'episode', i) for i < episodes"}
    p5 = G.p5(manifest, ladder, sweeps, run_id, seed_set, upstream_ok, h["status"], base_tuning=tuning)
    findings += p5["findings"]
    findings = G.sort_findings(findings)
    code = G.exit_code(findings, strict)
    gates = {g: {"status": G.gate_status(findings, g)} for g in ("P0", "P1", "P2", "P3")}
    gates["P0"]["contract"] = contract
    gates["P3"]["rubric_gate_pass"] = rubric["gate_pass"] if rubric else None
    gates["P4"] = {"status": h["status"], "path": h["path"] if human else "human.md (in the report dir)"}
    gates["P5"] = {k: p5[k] for k in ("status", "mechanic", "entries")}
    report = {"schema": REPORT_SCHEMA, "harness_version": __version__, "run_id": run_id, "cabinet": spec.cabinet, "sim": spec.public(),
              "seed": seed, "manifest": manifest, "config": config, "sweep_episodes": sweep_episodes if do_sweeps else 0,
              "ladder": ladder, "sweeps": sweeps, "rubric": rubric, "frames_dir": frames_rel, "gates": gates,
              "findings": findings, "exit_code": code, "strict": strict, "reproduce": reproduce}
    write(report, out_dir)
    return report
