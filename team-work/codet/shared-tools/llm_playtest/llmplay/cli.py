"""Command line: ``playtest run | providers | goals | validate-goal | report``.

Exit codes: 0 pass | 1 playtest failure (bugs / stuck / loop / crash / disconnect) | 2 bad input or missing/invalid API key |
3 environment (no Godot, Godot busy, bridge did not start).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import List, Optional, Sequence

from . import PROTOCOL, __version__
from .actions import ALL_ACTIONS, DEFAULT_ACTIONS, SEVERITIES
from .bridge import BridgeClient, BridgeError
from .client import ChatClient
from .frames import FrameSource
from .game import DEFAULT_PROJECT, GameError, GameSession
from .loop import Config, PlaytestRun
from .mock import SCENARIOS, MockClient
from .prompts import GoalError, list_goals, load_goal, validate_goal
from .providers import PRESETS, Provider, ProviderError, key_status, resolve
from .report import render_markdown, write_reports

PROG = "playtest"


def _die(msg: str, code: int = 2) -> int:
    print(f"{PROG}: error: {msg}", file=sys.stderr)
    return code


def _parse_target(s: str):
    if ":" in s:
        h, p = s.rsplit(":", 1)
    else:
        h, p = "127.0.0.1", s
    return h or "127.0.0.1", int(p)


def build_llm(a) -> tuple:
    """Returns (llm, meta). Raises ProviderError."""
    if a.provider == "mock":
        plan = None
        if a.mock_plan:
            try:
                plan = json.loads(Path(a.mock_plan).read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                raise ProviderError(f"--mock-plan: {e}")
            if not isinstance(plan, list):
                raise ProviderError("--mock-plan must be a JSON list")
        scen = a.mock_scenario or ("plan" if plan else "explore")
        try:
            m = MockClient(scen, seed=a.seed, plan=plan)
        except ValueError as e:
            raise ProviderError(str(e))
        return m, {"provider": "mock", "model": m.model, "scenario": scen, "base_url": "mock://offline"}
    r = resolve(a.provider, model=a.model, base_url=a.base_url, key_env=a.key_env, api_key_file=a.api_key_file, vision=a.vision)
    json_mode = r.provider.json_mode if a.json_mode is None else a.json_mode
    c = ChatClient(r.base_url, r.api_key, r.model, timeout=a.timeout, max_retries=a.max_retries, json_mode=json_mode,
                   temperature=a.temperature, max_tokens=a.max_reply_tokens)
    return c, r.public()


def cmd_run(a) -> int:
    t_start = time.time()
    try:
        goal = _load_goal_arg(a.goal)
        llm, meta = build_llm(a)
    except (GoalError, ProviderError) as e:
        return _die(str(e))
    if a.steps is not None and not 1 <= a.steps <= 1000:
        return _die("--steps must be 1..1000")
    if a.fail_on not in SEVERITIES:
        return _die("--fail-on must be one of " + ", ".join(SEVERITIES))
    allowed = [x.strip() for x in a.actions.split(",") if x.strip()] if a.actions else goal.get("allowed_actions") or list(DEFAULT_ACTIONS)
    bad = [x for x in allowed if x not in ALL_ACTIONS]
    if bad:
        return _die("unknown action(s) in --actions: " + ", ".join(bad))
    cfg = Config(max_steps=a.steps or goal["max_steps"], max_wall_s=a.max_wall, max_total_tokens=a.budget_tokens, seed=a.seed, start=a.start,
                 do_reset=not a.no_reset, stuck_window=a.stuck_window, stuck_eps=a.stuck_eps, loop_repeat=a.loop_repeat,
                 patience=a.patience, fail_on=a.fail_on, require_goal=a.require_goal, allowed=allowed, game_timeout_s=a.game_timeout)
    out_dir = Path(a.out_dir or Path("playtest-out") / time.strftime("%Y%m%d-%H%M%S")).resolve()    # absolute: Godot runs with another cwd
    views = [v for v in (a.views or "").split(",") if v]
    if a.vision and a.provider != "mock" and meta.get("model") and not a.model:
        meta["note"] = "vision model chosen by preset; pass --model to override"
    server, game = None, None
    try:
        if a.fake_bridge:
            from .fakebridge import FakeBridgeServer, FakeTown
            png = str(out_dir / "frames") if a.vision else None
            walled = a.mock_scenario == "stuck"          # a wall 3 m ahead so the pushing-forward scenario really gets stuck
            server = FakeBridgeServer(FakeTown(bounds=(-60.0, -3.0, 60.0, 60.0) if walled else (-60.0, -60.0, 60.0, 60.0), png_dir=png)).start()
            host, port, meta["target"] = "127.0.0.1", server.port, "fake bridge (no game)"
        elif a.snapshot:
            game = GameSession(a.project, godot=a.godot, render=a.render or a.vision, seed=a.seed, force=a.force_busy, keep=a.keep_snapshot,
                               log_dir=str(out_dir), port=a.snapshot_port)
            game.start()
            host, port = "127.0.0.1", game.port
            meta["target"] = f"snapshot of {a.project} (setup {game.setup_s}s, {'rendered under xvfb' if game.render else 'headless fast'})"
        else:
            try:
                host, port = _parse_target(a.connect) if a.connect else (a.host, a.port)
            except ValueError:
                return _die("--connect must be PORT or HOST:PORT")
            meta["target"] = f"live bridge {host}:{port}"
        try:
            bridge = BridgeClient(host, port, connect_timeout=a.connect_timeout, call_timeout=a.bridge_timeout or (300.0 if (a.render or a.vision) else 120.0))
        except BridgeError as e:
            return _die(str(e))
        frames = FrameSource(views or ["first"], a.capture_cmd or "") if a.vision else None
        verbose = (lambda r: print(f"  step {r['n']:>3} {r['action']:<10} {json.dumps(r['args'], separators=(',', ':'))[:60]:<60} "
                                   f"{'ok' if r.get('bridge_ok') else ('DONE' if r.get('done') else 'ERR ' + str(r.get('error')))}", flush=True)) if not a.quiet else None
        try:
            bridge.connect()
        except BridgeError as e:
            rep = _failed_report(goal, cfg, meta, str(e))
            paths = write_reports(rep, out_dir)
            print(f"PLAYTEST FAIL steps=0 stop=bridge_disconnect report={paths['md']}")
            return 1
        try:
            rep = PlaytestRun(bridge, llm, goal, cfg, frames, meta, verbose).run()
        finally:
            try:
                if (game or server) and bridge._sock is not None:
                    bridge.call("quit", timeout=5)
            except BridgeError:
                pass
            bridge.close()
    except GameError as e:
        return _die(str(e), 3)
    finally:
        if server:
            server.stop()
        if game:
            game.stop()
    paths = write_reports(rep, out_dir)
    print(f"PLAYTEST {rep['verdict'].upper()} steps={rep['run']['steps_taken']} stop={rep['stop_reason']} bugs={len(rep['bugs'])} "
          f"failures={len(rep['failures'])} tokens={rep['llm']['tokens']['total']} wall={rep['wall_s']}s report={paths['md']}")
    for f in rep["failures"][:10]:
        print(f"  [{f['severity']}] step {f['step']} {f['kind']}{' x' + str(f['count']) if f.get('count', 1) > 1 else ''}: {f['detail'][:160]}")
    return int(rep["exit_code"])


def _failed_report(goal, cfg, meta, why: str):
    from .loop import REPORT_SCHEMA
    from .detectors import Coverage
    from .loop import _lat
    cov = Coverage().summary()
    an = [{"kind": "bridge_disconnect", "severity": "critical", "step": 0, "detail": why, "source": "bridge", "recovered": False}]
    return {"schema": REPORT_SCHEMA, "tool": "llm_playtest", "version": __version__, "protocol": PROTOCOL, "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "wall_s": 0.0, "verdict": "fail", "exit_code": 1, "stop_reason": "bridge_disconnect",
            "goal": {"id": goal["id"], "title": goal["title"], "text": goal["goal"], "persona": goal["persona"], "model_claimed_done": False,
                     "model_goal_met": None, "conditions_met": None, "success_conditions": goal.get("success") or {}},
            "run": {"seed": cfg.seed, "start": cfg.start, "max_steps": cfg.max_steps, "steps_taken": 0, "vision": False, "fail_on": cfg.fail_on,
                    "allowed_actions": cfg.allowed, "thresholds": {}}, "meta": meta, "bridge": {"hello": {}, "calls": 0, "latency_s": _lat([])},
            "llm": {"latency_s": _lat([]), "tokens": {"prompt": 0, "completion": 0, "total": 0}, "calls": 0, "retries": 0, "malformed_replies": 0,
                    "repaired": 0, "fallbacks": 0, "dropped_args": 0, "llm_errors": 0, "frames_sent": 0, "frames_missing": 0},
            "failures": [{k: an[0][k] for k in ("kind", "severity", "step", "detail")}], "anomalies": an, "bugs": [], "coverage": cov, "steps": []}


def _load_goal_arg(g: Optional[str]):
    if not g:
        return load_goal("explore_room")
    try:
        return load_goal(g)
    except GoalError:
        if len(g.split()) >= 3:
            return load_goal(text=g)
        raise


def cmd_providers(a) -> int:
    ks = key_status()
    rows = []
    for p in PRESETS.values():
        rows.append({"name": p.name, "base_url": p.base_url, "key_env": p.key_env, "key": ("n/a" if not p.needs_key else ks.get(p.key_env, "unset")),
                     "default_model": p.default_model, "vision_model": p.vision_model, "json_mode": p.json_mode, "notes": p.notes})
    if a.json:
        print(json.dumps(rows, indent=2))
    else:
        print(f"{'provider':<11}{'key env':<22}{'key':<7}{'default model'}")
        for r in rows:
            print(f"{r['name']:<11}{r['key_env'] or '-':<22}{r['key']:<7}{r['default_model'] or '(required: --model)'}")
    return 0


def cmd_goals(a) -> int:
    for n in list_goals():
        g = load_goal(n)
        print(f"{n:<18}{g['max_steps']:>4} steps  {g['title']}")
    return 0


def cmd_validate_goal(a) -> int:
    try:
        g = validate_goal(json.loads(Path(a.file).read_text(encoding="utf-8")))
    except (OSError, ValueError, GoalError) as e:
        return _die(f"{a.file}: {e}")
    print(f"goal {g['id']!r} OK ({g['max_steps']} steps)")
    return 0


def cmd_report(a) -> int:
    try:
        rep = json.loads(Path(a.file).read_text(encoding="utf-8"))
        sys.stdout.write(render_markdown(rep))
    except (OSError, ValueError, KeyError) as e:
        return _die(f"{a.file}: {e}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog=PROG, description="Let a cloud LLM play-test the game through the wbt-agent/1 AgentBridge.")
    p.add_argument("--version", action="version", version=f"{PROG} {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run one playtest")
    t = r.add_argument_group("target (default: connect to 127.0.0.1:8765)")
    t.add_argument("--connect", metavar="[HOST:]PORT", help="an already-running bridge (live build, SimAgentBridge via `chartest bridge-serve`, ...)")
    t.add_argument("--host", default="127.0.0.1")
    t.add_argument("--port", type=int, default=8765)
    t.add_argument("--snapshot", action="store_true", help="copy godot_slice to a temp dir, launch Godot on the copy, play there")
    t.add_argument("--project", default=DEFAULT_PROJECT, help="Godot project to snapshot (read-only)")
    t.add_argument("--snapshot-port", type=int, default=0, help="TCP port for the snapshot's bridge (0 = pick a free one, never collides with a live game on 8765)")
    t.add_argument("--render", action="store_true", help="with --snapshot: run windowed under xvfb + software Vulkan (screenshots work; slower)")
    t.add_argument("--godot", help="Godot binary")
    t.add_argument("--force-busy", action="store_true", help="start even if another Godot process is running")
    t.add_argument("--keep-snapshot", action="store_true")
    t.add_argument("--fake-bridge", action="store_true", help="serve the built-in fake wbt-agent/1 town (no game needed)")
    m = r.add_argument_group("model")
    m.add_argument("--provider", default="grok", choices=sorted(PRESETS))
    m.add_argument("--model")
    m.add_argument("--base-url")
    m.add_argument("--key-env", help="read the API key from this environment variable instead of the preset's")
    m.add_argument("--api-key-file", help="read the API key from this file (first line)")
    m.add_argument("--timeout", type=float, default=60.0, help="seconds per LLM request")
    m.add_argument("--max-retries", type=int, default=3)
    m.add_argument("--temperature", type=float, default=0.2)
    m.add_argument("--max-reply-tokens", type=int, default=700)
    m.add_argument("--json-mode", dest="json_mode", action="store_true", default=None)
    m.add_argument("--no-json-mode", dest="json_mode", action="store_false")
    m.add_argument("--mock-scenario", choices=SCENARIOS)
    m.add_argument("--mock-plan", help="JSON list of decisions (or raw strings) for the mock backend")
    g = r.add_argument_group("what to test")
    g.add_argument("--goal", help="built-in goal (see `playtest goals`), a goal JSON file, or free text describing the goal")
    g.add_argument("--steps", type=int, help="max model turns (default: the goal's max_steps)")
    g.add_argument("--seed", type=int, default=1)
    g.add_argument("--start", default="day1", choices=["day1", "day2"])
    g.add_argument("--no-reset", action="store_true", help="do not send reset (attach to a game already in progress)")
    g.add_argument("--actions", help="comma list overriding the allowed actions")
    g.add_argument("--vision", action="store_true", help="attach screenshots as image_url blocks (needs a rendered bridge)")
    g.add_argument("--views", default="first", help="bridge views to request with --vision: first,second,third")
    g.add_argument("--capture-cmd", help="fallback frame hook: a command template with {out} that writes a PNG")
    d = r.add_argument_group("detectors and limits")
    d.add_argument("--stuck-window", type=int, default=6)
    d.add_argument("--stuck-eps", type=float, default=0.5, help="metres")
    d.add_argument("--loop-repeat", type=int, default=4)
    d.add_argument("--patience", type=int, default=3, help="steps a warning may persist before it fails the run")
    d.add_argument("--fail-on", default="major", choices=SEVERITIES)
    d.add_argument("--require-goal", action="store_true", help="exit 1 when the goal is not completed")
    d.add_argument("--max-wall", type=float, default=900.0, help="seconds")
    d.add_argument("--budget-tokens", type=int, default=0, help="stop after this many total tokens (0 = no limit)")
    d.add_argument("--game-timeout", type=float, help="per-action game-time timeout sent to the bridge (timeout_s)")
    d.add_argument("--bridge-timeout", type=float, default=None, help="seconds to wait for one bridge reply (default 120; 300 with --render/--vision: software rendering compiles shaders on the first frame, ~110 s measured)")
    d.add_argument("--connect-timeout", type=float, default=30.0)
    o = r.add_argument_group("output")
    o.add_argument("--out-dir", help="report.md / report.json go here (default ./playtest-out/<time>)")
    o.add_argument("-q", "--quiet", action="store_true")
    r.set_defaults(fn=cmd_run)
    s = sub.add_parser("providers", help="list presets and whether each API key env var is set (never the value)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_providers)
    sub.add_parser("goals", help="list built-in goals").set_defaults(fn=cmd_goals)
    s = sub.add_parser("validate-goal", help="validate a goal JSON file")
    s.add_argument("file")
    s.set_defaults(fn=cmd_validate_goal)
    s = sub.add_parser("report", help="render a saved report.json as Markdown")
    s.add_argument("file")
    s.set_defaults(fn=cmd_report)
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = build_parser()
    try:
        a = p.parse_args(argv)
    except SystemExit as e:
        return int(e.code) if isinstance(e.code, int) else 2
    try:
        return a.fn(a)
    except KeyboardInterrupt:
        return _die("interrupted", 130)
