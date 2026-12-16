#!/usr/bin/env python3
"""Run a multi-step Godot bench/shots/movie/export recipe on top of godot_headless.

Recipes are JSON files (see college-hacker-game/tools/godot_runs/recipes/). Paths are
placeholders such as ``{project}``, ``{log_dir}``, ``{renders}`` — never hard-coded in the runner.
The original shell scripts in gamer_grok_tools/ are left untouched.

CLI::

    recipe_runner.py --recipe FILE --dry-run
    recipe_runner.py --recipe-dir DIR --list
    recipe_runner.py RECIPE_NAME --recipe-dir DIR [--project DIR] [--log-dir DIR] [--root DIR]
                                 [--godot BIN] [--no-wait] [--fail-fast] [--dry-run] [--json]

Exit codes: 0 all steps ok, 1 a step failed, 2 bad input, 3 environment problem,
5 a required marker was missing, 124 a step timed out. If several apply, the first
of 124, 5, 3, 1 wins. Done-markers (SHOTS_DONE, ...) are printed only on full success
(so a waiter is not unblocked by a failed run); pass --always-done to match the old scripts.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence

import godot_headless as gh

PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")
STEP_TYPES = frozenset({
    "godot_run", "godot_export", "ffmpeg", "ffprobe_duration",
    "wait_for", "sleep", "mkdir", "ls", "command", "echo",
})
DEFAULT_ROOTS = ("/workspace/college-hacker-game",)
DEFAULT_LOG_DIRS = ("/workspace/gamer_grok_tools",)


class RecipeError(gh.GodotToolError):
    exit_code = 2


def expand(value: Any, ctx: Dict[str, str]) -> Any:
    if isinstance(value, str):
        def repl(m):
            k = m.group(1)
            if k not in ctx:
                raise RecipeError(f"unknown placeholder {{{k}}}; known: {', '.join(sorted(ctx))}")
            return str(ctx[k])
        return PLACEHOLDER.sub(repl, value)
    if isinstance(value, list):
        return [expand(v, ctx) for v in value]
    if isinstance(value, dict):
        return {k: expand(v, ctx) for k, v in value.items()}
    return value


def load_recipe(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        raise RecipeError(f"recipe not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise RecipeError(f"invalid JSON in {path}: {e}") from e
    if not isinstance(data, dict):
        raise RecipeError(f"{path} must contain a JSON object")
    if not data.get("name") or not isinstance(data.get("steps"), list) or not data["steps"]:
        raise RecipeError(f"{path} needs a 'name' and a non-empty 'steps' list")
    defaults = data.get("defaults") or {}
    if defaults and not isinstance(defaults, dict):
        raise RecipeError(f"{path} 'defaults' must be an object")
    for i, step in enumerate(data["steps"]):
        if not isinstance(step, dict):
            raise RecipeError(f"{path} step {i} must be an object")
        typ = step.get("type", defaults.get("type"))
        if typ not in STEP_TYPES:
            raise RecipeError(f"{path} step {i} has unknown type {typ!r}; "
                              f"choose from: {', '.join(sorted(STEP_TYPES))}")
    return data


def list_recipes(recipe_dir: Path) -> List[Path]:
    if not recipe_dir.is_dir():
        raise RecipeError(f"recipe directory not found: {recipe_dir}")
    return sorted(p for p in recipe_dir.glob("*.json") if p.is_file())


def find_recipe(recipe_dir: Path, name: str) -> Path:
    exact = recipe_dir / f"{name}.json"
    if exact.is_file():
        return exact
    names = [p.stem for p in list_recipes(recipe_dir)]
    raise RecipeError(f"unknown recipe {name!r}; available: {', '.join(names) or '(none)'}")


def default_paths(root: Optional[str] = None, env: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Resolve root / project / log_dir / renders from flags, env, or well-known locations."""
    env = os.environ if env is None else env
    root_s = root or env.get("HBT_ROOT") or next((r for r in DEFAULT_ROOTS if os.path.isdir(r)), None)
    if not root_s:
        raise RecipeError("no --root / $HBT_ROOT and no default game checkout found")
    root_p = Path(root_s).resolve()
    project = env.get("HBT_PROJECT") or str(root_p / "godot_slice")
    log_default = env.get("HBT_LOG_DIR")
    if not log_default:
        log_default = next((d for d in DEFAULT_LOG_DIRS if os.path.isdir(d)), str(root_p / "tools" / "godot_runs" / "logs"))
    renders = env.get("HBT_RENDERS") or str(root_p / "renders")
    return {
        "root": str(root_p),
        "project": str(Path(project)),
        "log_dir": log_default,
        "renders": renders,
        "web_export": env.get("HBT_WEB_EXPORT") or str(root_p / "web-export"),
        "win_export": env.get("HBT_WIN_EXPORT") or str(root_p / "windows-export"),
        "tmp_dir": env.get("HBT_TMP_DIR") or "/tmp",
    }


def loadavg(read: Optional[Callable[[], str]] = None) -> str:
    try:
        text = (read or (lambda: Path("/proc/loadavg").read_text()))()
        return " ".join(text.split()[:3])
    except OSError:
        return "?"


def now_time(clock: Optional[Callable[[], str]] = None) -> str:
    if clock:
        return clock()
    return time.strftime("%H:%M:%S")


def build_ffmpeg_command(src: str, dst: str, crf: int = 20) -> List[str]:
    if not src or src.endswith(os.sep) or not dst or dst.endswith(os.sep):
        raise RecipeError("ffmpeg input and output must be file paths")
    if not isinstance(crf, int) or not 0 <= crf <= 51:
        raise RecipeError(f"ffmpeg crf must be 0-51 (got {crf!r})")
    ffmpeg = shutil.which("ffmpeg") or "ffmpeg"
    return [ffmpeg, "-y", "-loglevel", "error", "-i", src,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(crf), "-an", dst]


def build_ffprobe_command(path: str) -> List[str]:
    if not path or path.endswith(os.sep):
        raise RecipeError("ffprobe path must be a file")
    ffprobe = shutil.which("ffprobe") or "ffprobe"
    return [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]


def merge_step(defaults: Dict[str, Any], step: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(defaults)
    out.update(step)
    return out


def _exit_rank(code: int) -> int:
    order = {124: 0, 5: 1, 3: 2, 1: 3, 0: 9}
    return order.get(code, 4)


def combine_exit(codes: Sequence[int]) -> int:
    nonzero = [c for c in codes if c]
    if not nonzero:
        return 0
    return sorted(nonzero, key=_exit_rank)[0]


class RecipeRunner:
    def __init__(self, *, godot: str, dry_run: bool = False, no_wait: bool = False,
                 fail_fast: bool = False, always_done: bool = False,
                 clock: Optional[Callable[[], str]] = None,
                 loadavg_fn: Optional[Callable[[], str]] = None,
                 ffmpeg_bin: Optional[str] = None, ffprobe_bin: Optional[str] = None):
        self.godot = godot
        self.dry_run = dry_run
        self.no_wait = no_wait
        self.fail_fast = fail_fast
        self.always_done = always_done
        self.clock = clock
        self.loadavg_fn = loadavg_fn
        self.ffmpeg_bin = ffmpeg_bin
        self.ffprobe_bin = ffprobe_bin
        self.printed: List[str] = []

    def emit(self, line: str) -> None:
        self.printed.append(line)
        print(line, flush=True)

    def start_line(self, template: Optional[str], ctx: Dict[str, str]) -> None:
        if not template:
            return
        ctx = dict(ctx)
        ctx["time"] = now_time(self.clock)
        ctx["loadavg"] = loadavg(self.loadavg_fn)
        self.emit(expand(template, ctx))

    def run(self, recipe: Dict[str, Any], ctx: Dict[str, str]) -> Dict[str, Any]:
        defaults = recipe.get("defaults") or {}
        if not isinstance(defaults, dict):
            raise RecipeError("defaults must be an object")
        results: List[Dict[str, Any]] = []
        exit_codes: List[int] = []
        for i, raw in enumerate(recipe["steps"]):
            step = merge_step(defaults, raw)
            typ = step["type"]
            sid = step.get("id") or f"step{i}"
            ctx_i = dict(ctx)
            try:
                rec = self._run_step(typ, step, ctx_i, sid)
            except gh.GodotToolError as e:
                rec = {"id": sid, "type": typ, "status": "error", "exit": e.exit_code, "error": str(e)}
                self.emit(f"recipe_runner: error in {sid}: {e}")
            results.append(rec)
            exit_codes.append(int(rec.get("exit") or 0))
            if self.fail_fast and rec.get("exit"):
                break
        overall = combine_exit(exit_codes)
        done = recipe.get("done_marker")
        if done:
            tag = done if (overall == 0 or self.always_done) else done.replace("_DONE", "_FAILED")
            if not tag.endswith("FAILED") and overall != 0:
                tag = f"{done}_FAILED" if not done.endswith("_DONE") else done[:-5] + "_FAILED"
            self.start_line(f"{tag} {{time}}" + (" load {loadavg}" if recipe.get("done_loadavg") else ""), ctx)
        return {"name": recipe["name"], "ok": overall == 0, "exit": overall, "steps": results,
                "printed": self.printed}

    def _run_step(self, typ: str, step: Dict[str, Any], ctx: Dict[str, str], sid: str) -> Dict[str, Any]:
        self.start_line(step.get("announce"), ctx)
        if typ == "echo":
            return self._echo(step, ctx, sid)
        if typ == "mkdir":
            return self._mkdir(step, ctx, sid)
        if typ == "ls":
            return self._ls(step, ctx, sid)
        if typ == "sleep":
            return self._sleep(step, sid)
        if typ == "wait_for":
            return self._wait_for(step, ctx, sid)
        if typ == "godot_run":
            return self._godot_run(step, ctx, sid)
        if typ == "godot_export":
            return self._godot_export(step, ctx, sid)
        if typ == "ffmpeg":
            return self._ffmpeg(step, ctx, sid)
        if typ == "ffprobe_duration":
            return self._ffprobe(step, ctx, sid)
        if typ == "command":
            return self._command(step, ctx, sid)
        raise RecipeError(f"unhandled type {typ}")

    def _echo(self, step, ctx, sid):
        if not step.get("message"):
            raise RecipeError("echo needs 'message'")
        self.start_line(step["message"], ctx)
        return {"id": sid, "type": "echo", "status": "ok", "exit": 0}

    def _mkdir(self, step, ctx, sid):
        path = Path(expand(step.get("path") or "", ctx))
        if not path.parts:
            raise RecipeError("mkdir needs 'path'")
        if self.dry_run:
            self.emit(f"mkdir -p {path}")
            return {"id": sid, "type": "mkdir", "status": "dry_run", "exit": 0, "cmd": ["mkdir", "-p", str(path)]}
        path.mkdir(parents=True, exist_ok=True)
        return {"id": sid, "type": "mkdir", "status": "ok", "exit": 0, "path": str(path)}

    def _ls(self, step, ctx, sid):
        paths = expand(step.get("paths") or ([step["path"]] if step.get("path") else []), ctx)
        if not paths:
            raise RecipeError("ls needs 'path' or 'paths'")
        cmd = ["ls", "-la", *paths]
        if self.dry_run:
            self.emit(" ".join(shlex.quote(c) for c in cmd))
            return {"id": sid, "type": "ls", "status": "dry_run", "exit": 0, "cmd": cmd}
        res = gh.run_with_timeout(cmd, timeout=float(step.get("timeout") or 30))
        if res["output"]:
            self.emit(res["output"].rstrip("\n"))
        code = 0 if res["returncode"] == 0 and not res["timed_out"] else (124 if res["timed_out"] else 1)
        return {"id": sid, "type": "ls", "status": "ok" if code == 0 else "failed", "exit": code, "cmd": cmd}

    def _sleep(self, step, sid):
        seconds = step.get("seconds")
        if not isinstance(seconds, (int, float)) or seconds < 0:
            raise RecipeError("sleep needs non-negative 'seconds'")
        if self.dry_run or self.no_wait:
            self.emit(f"# sleep {seconds}s skipped ({'dry-run' if self.dry_run else '--no-wait'})")
            return {"id": sid, "type": "sleep", "status": "skipped", "exit": 0, "seconds": seconds}
        time.sleep(seconds)
        return {"id": sid, "type": "sleep", "status": "ok", "exit": 0, "seconds": seconds}

    def _wait_for(self, step, ctx, sid):
        path = Path(expand(step.get("file") or "", ctx))
        pattern = expand(step.get("pattern") or "", ctx)
        if not pattern:
            raise RecipeError("wait_for needs 'file' and 'pattern'")
        try:
            rx = re.compile(pattern)
        except re.error as e:
            raise RecipeError(f"invalid wait_for pattern {pattern!r}: {e}") from e
        interval = float(step.get("interval") or 10)
        timeout = float(step.get("timeout") or 7200)
        if interval <= 0 or timeout <= 0:
            raise RecipeError("wait_for interval and timeout must be > 0")
        if self.dry_run or self.no_wait:
            self.emit(f"# wait for {pattern!r} in {path} skipped ({'dry-run' if self.dry_run else '--no-wait'})")
            return {"id": sid, "type": "wait_for", "status": "skipped", "exit": 0, "file": str(path)}
        deadline = time.time() + timeout
        while True:
            try:
                text = path.read_text(errors="replace") if path.is_file() else ""
            except OSError:
                text = ""
            if rx.search(text):
                return {"id": sid, "type": "wait_for", "status": "ok", "exit": 0, "file": str(path)}
            if time.time() >= deadline:
                self.emit(f"recipe_runner: timed out waiting for {pattern!r} in {path}")
                return {"id": sid, "type": "wait_for", "status": "timeout", "exit": 124, "file": str(path)}
            time.sleep(interval)

    def _godot_run(self, step, ctx, sid):
        project = gh.validate_project(ctx["project"])
        scene = step.get("scene")
        if scene:
            scene = gh.validate_scene(project, expand(scene, ctx))
        game_args = expand(list(step.get("game_args") or []), ctx)
        write_movie = expand(step["write_movie"], ctx) if step.get("write_movie") else None
        log_path = expand(step["log"], ctx) if step.get("log") else None
        extra_env = expand(dict(step.get("env") or {}), ctx)
        cmd = gh.build_run_command(
            self.godot, project, scene,
            xvfb=bool(step.get("xvfb", False)),
            resolution=expand(step.get("resolution") or "1280x720", ctx),
            headless=bool(step.get("headless", False)),
            rendering_driver=expand(step["rendering_driver"], ctx) if step.get("rendering_driver") else None,
            quit_after=step.get("quit_after"),
            game_args=game_args,
            write_movie=write_movie,
            fixed_fps=step.get("fixed_fps"),
            window_resolution=expand(step["window_resolution"], ctx) if step.get("window_resolution") else None,
        )
        timeout = float(step.get("timeout") or 600)
        if timeout <= 0:
            raise RecipeError("timeout must be > 0")
        if self.dry_run:
            self.emit(" ".join(shlex.quote(c) for c in cmd))
            return {"id": sid, "type": "godot_run", "status": "dry_run", "exit": 0, "cmd": cmd, "log": log_path}
        env = gh._env_for(bool(step.get("lavapipe", False)), extra=extra_env or None)
        if write_movie:
            Path(write_movie).parent.mkdir(parents=True, exist_ok=True)
        res = gh.run_with_timeout(cmd, timeout, env=env, cwd=str(project))
        if log_path:
            Path(log_path).parent.mkdir(parents=True, exist_ok=True)
            Path(log_path).write_text(res["output"])  # type: ignore[arg-type]
        markers = gh.parse_markers(res["output"], step.get("markers") or [])
        filtered = gh.filter_lines(
            res["output"],
            include=step.get("filter"),
            exclude=step.get("filter_exclude"),
            head=step.get("head"),
            tail=step.get("tail"),
        ) if (step.get("filter") or step.get("filter_exclude") or step.get("head") is not None
              or step.get("tail") is not None) else None
        if filtered is not None:
            if filtered:
                self.emit("\n".join(filtered))
        if step.get("announce_exit"):
            ctx_rc = dict(ctx)
            ctx_rc["rc"] = str(res["returncode"])
            self.start_line(step["announce_exit"], ctx_rc)
        if res["timed_out"]:
            code = 124
            status = "timeout"
        elif res["returncode"] != 0:
            code, status = 1, "failed"
        elif step.get("require_marker") and step.get("markers") and not markers:
            code, status = 5, "no_marker"
        else:
            code, status = 0, "ok"
        return {"id": sid, "type": "godot_run", "status": status, "exit": code, "cmd": cmd,
                "log": log_path, "returncode": res["returncode"], "timed_out": res["timed_out"],
                "seconds": res["seconds"], "markers": markers, "filtered": filtered}

    def _godot_export(self, step, ctx, sid):
        project = gh.validate_project(ctx["project"])
        out = expand(step.get("out") or "", ctx)
        preset = expand(step.get("preset") or "", ctx)
        log_path = expand(step["log"], ctx) if step.get("log") else None
        cmd = gh.build_export_command(self.godot, project, preset, out, bool(step.get("debug", False)))
        timeout = float(step.get("timeout") or 1800)
        if timeout <= 0:
            raise RecipeError("timeout must be > 0")
        if self.dry_run:
            self.emit(" ".join(shlex.quote(c) for c in cmd))
            return {"id": sid, "type": "godot_export", "status": "dry_run", "exit": 0, "cmd": cmd, "out": out}
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        res = gh.run_with_timeout(cmd, timeout, cwd=str(project))
        if log_path:
            Path(log_path).parent.mkdir(parents=True, exist_ok=True)
            Path(log_path).write_text(res["output"])  # type: ignore[arg-type]
        if step.get("announce_exit"):
            ctx_rc = dict(ctx)
            ctx_rc["rc"] = str(res["returncode"])
            self.start_line(step["announce_exit"], ctx_rc)
        if res["timed_out"]:
            code, status = 124, "timeout"
        elif res["returncode"] != 0:
            code, status = 1, "failed"
        elif not Path(out).exists():
            self.emit(f"recipe_runner: export exited 0 but output is missing: {out}")
            code, status = 1, "missing_output"
        else:
            code, status = 0, "ok"
        return {"id": sid, "type": "godot_export", "status": status, "exit": code, "cmd": cmd,
                "out": out, "log": log_path, "returncode": res["returncode"]}

    def _ffmpeg(self, step, ctx, sid):
        src = expand(step.get("input") or "", ctx)
        dst = expand(step.get("output") or "", ctx)
        crf = int(step.get("crf", 20))
        cmd = build_ffmpeg_command(src, dst, crf)
        if self.ffmpeg_bin:
            cmd[0] = self.ffmpeg_bin
        timeout = float(step.get("timeout") or 600)
        if self.dry_run:
            self.emit(" ".join(shlex.quote(c) for c in cmd))
            return {"id": sid, "type": "ffmpeg", "status": "dry_run", "exit": 0, "cmd": cmd}
        if not shutil.which(cmd[0]) and not (os.path.isfile(cmd[0]) and os.access(cmd[0], os.X_OK)):
            raise gh.EnvironmentProblem(f"ffmpeg not found: {cmd[0]}")
        Path(dst).parent.mkdir(parents=True, exist_ok=True)
        res = gh.run_with_timeout(cmd, timeout)
        if res["output"]:
            self.emit(res["output"].rstrip("\n"))
        if res["timed_out"] or res["returncode"] != 0:
            return {"id": sid, "type": "ffmpeg", "status": "timeout" if res["timed_out"] else "failed",
                    "exit": 124 if res["timed_out"] else 1, "cmd": cmd}
        if not Path(dst).exists():
            self.emit(f"recipe_runner: ffmpeg exited 0 but output is missing: {dst}")
            return {"id": sid, "type": "ffmpeg", "status": "missing_output", "exit": 1, "cmd": cmd}
        if step.get("delete_input"):
            Path(src).unlink(missing_ok=True)
        return {"id": sid, "type": "ffmpeg", "status": "ok", "exit": 0, "cmd": cmd, "output": dst}

    def _ffprobe(self, step, ctx, sid):
        path = expand(step.get("file") or "", ctx)
        cmd = build_ffprobe_command(path)
        if self.ffprobe_bin:
            cmd[0] = self.ffprobe_bin
        if self.dry_run:
            self.emit(" ".join(shlex.quote(c) for c in cmd))
            return {"id": sid, "type": "ffprobe_duration", "status": "dry_run", "exit": 0, "cmd": cmd}
        if not Path(path).is_file():
            raise RecipeError(f"ffprobe: file not found: {path}")
        res = gh.run_with_timeout(cmd, float(step.get("timeout") or 30))
        if res["output"]:
            self.emit(res["output"].rstrip("\n"))
        code = 0 if res["returncode"] == 0 and not res["timed_out"] else (124 if res["timed_out"] else 1)
        return {"id": sid, "type": "ffprobe_duration", "status": "ok" if code == 0 else "failed",
                "exit": code, "cmd": cmd, "duration": (res["output"] or "").strip()}

    def _command(self, step, ctx, sid):
        argv = expand(list(step.get("argv") or []), ctx)
        if not argv:
            raise RecipeError("command needs 'argv'")
        cwd = expand(step["cwd"], ctx) if step.get("cwd") else ctx.get("root")
        tail_n = step.get("tail")
        timeout = float(step.get("timeout") or 900)
        if self.dry_run:
            self.emit(" ".join(shlex.quote(c) for c in argv))
            return {"id": sid, "type": "command", "status": "dry_run", "exit": 0, "cmd": argv}
        res = gh.run_with_timeout(argv, timeout, cwd=cwd)
        out = res["output"] or ""
        if tail_n:
            out = "\n".join(out.splitlines()[-int(tail_n):])
        if out:
            self.emit(out.rstrip("\n"))
        if step.get("announce_exit"):
            ctx_rc = dict(ctx)
            ctx_rc["rc"] = str(res["returncode"])
            self.start_line(step["announce_exit"], ctx_rc)
        if res["timed_out"]:
            code, status = 124, "timeout"
        elif res["returncode"] != 0:
            code, status = 1, "failed"
        else:
            code, status = 0, "ok"
        return {"id": sid, "type": "command", "status": status, "exit": code, "cmd": argv,
                "returncode": res["returncode"]}


def build_context(args, env=None) -> Dict[str, str]:
    env = os.environ if env is None else env
    paths = default_paths(getattr(args, "root", None), env)
    if getattr(args, "project", None):
        paths["project"] = str(Path(args.project))
    if getattr(args, "log_dir", None):
        paths["log_dir"] = str(Path(args.log_dir))
    if getattr(args, "renders", None):
        paths["renders"] = str(Path(args.renders))
    if getattr(args, "web_export", None):
        paths["web_export"] = str(Path(args.web_export))
    if getattr(args, "win_export", None):
        paths["win_export"] = str(Path(args.win_export))
    if getattr(args, "tmp_dir", None):
        paths["tmp_dir"] = str(Path(args.tmp_dir))
    return paths


def main(argv: Optional[Sequence[str]] = None, *, default_recipe_dir: Optional[Path] = None,
         default_root: Optional[str] = None) -> int:
    ap = argparse.ArgumentParser(prog="recipe_runner", description=__doc__.split("\n\n")[0])
    ap.add_argument("recipe_name", nargs="?", help="recipe stem (e.g. v9_bench) from --recipe-dir")
    ap.add_argument("--recipe", help="path to a recipe JSON file")
    ap.add_argument("--recipe-dir", default=str(default_recipe_dir) if default_recipe_dir else None)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--root", default=default_root, help="game root (default: $HBT_ROOT or /workspace/college-hacker-game)")
    ap.add_argument("--project", help="Godot project directory (default: {root}/godot_slice)")
    ap.add_argument("--log-dir", help="replaces {log_dir}; default $HBT_LOG_DIR or /workspace/gamer_grok_tools")
    ap.add_argument("--renders", help="replaces {renders}; default {root}/renders")
    ap.add_argument("--web-export", help="replaces {web_export}")
    ap.add_argument("--win-export", help="replaces {win_export}")
    ap.add_argument("--tmp-dir", help="replaces {tmp_dir}; default /tmp")
    ap.add_argument("--godot", help="Godot binary (default: same lookup as godot_headless)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-wait", action="store_true", help="skip sleep and wait_for steps")
    ap.add_argument("--fail-fast", action="store_true")
    ap.add_argument("--always-done", action="store_true",
                    help="print the DONE marker even if a step failed (old script behaviour)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.list:
            if not a.recipe_dir:
                raise RecipeError("--list needs --recipe-dir")
            for p in list_recipes(Path(a.recipe_dir)):
                rec = load_recipe(p)
                print(f"{rec['name']:20} {rec.get('description') or p.name}")
            return 0
        path = Path(a.recipe) if a.recipe else None
        if not path:
            if not a.recipe_name or not a.recipe_dir:
                raise RecipeError("pass RECIPE_NAME with --recipe-dir, or --recipe FILE")
            path = find_recipe(Path(a.recipe_dir), a.recipe_name)
        recipe = load_recipe(path)
        ctx = build_context(a)
        godot = gh.resolve_godot(a.godot)
        runner = RecipeRunner(godot=godot, dry_run=a.dry_run, no_wait=a.no_wait,
                              fail_fast=a.fail_fast, always_done=a.always_done)
        result = runner.run(recipe, ctx)
        if a.json:
            # commands are lists of strings; markers may contain objects
            slim = dict(result)
            slim.pop("printed", None)
            print(json.dumps(slim, indent=2, default=str))
        return int(result["exit"])
    except gh.GodotToolError as e:
        print(f"recipe_runner: error: {e}", file=sys.stderr)
        return e.exit_code


if __name__ == "__main__":
    sys.exit(main())
