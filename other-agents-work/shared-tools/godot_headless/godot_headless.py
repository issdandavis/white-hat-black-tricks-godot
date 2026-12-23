#!/usr/bin/env python3
"""godot_headless: run a Godot 4 project headless (optionally under xvfb) with validation,
hard timeouts, log capture and structured marker parsing.

Replaces the copy-pasted ``xvfb-run ... timeout ... | grep BENCH`` shell scripts.  It never edits the
project; it only launches Godot and reads its output.

CLI::

    godot_headless.py doctor [--godot BIN]
    godot_headless.py run    --project DIR [--scene res://scenes/main.tscn] [--xvfb] [--lavapipe]
                             [--headless] [--quit-after N] [--timeout SEC] [--marker BENCH ...]
                             [--write-movie PATH] [--fixed-fps N] [--window-resolution WxH]
                             [--env NAME=VALUE] [--filter REGEX] [--log FILE] [--dry-run] [--json]
                             [-- GAME_ARGS...]
    godot_headless.py export --project DIR --preset NAME --out PATH [--debug] [--timeout SEC] [--dry-run]
    godot_headless.py parse  LOGFILE --marker BENCH [--marker SMOKE ...]

Exit codes: 0 ok, 1 Godot exited non-zero, 2 bad input, 3 environment problem (binary missing...),
124 timeout (killed whole process group), 5 a required marker never appeared (--require-marker).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence

DEFAULT_GODOT_CANDIDATES = ("/workspace/gamedev/bin/godot", "godot", "godot4")
LAVAPIPE_ICD = "/usr/share/vulkan/icd.d/lvp_icd.json"


class GodotToolError(Exception):
    exit_code = 2


class EnvironmentProblem(GodotToolError):
    exit_code = 3


def resolve_godot(explicit: Optional[str] = None, env: Optional[Dict[str, str]] = None) -> str:
    """--godot > $GODOT > known locations > PATH. Returns an absolute executable path."""
    env = os.environ if env is None else env
    cands = [explicit] if explicit else [env.get("GODOT"), *DEFAULT_GODOT_CANDIDATES]
    tried = []
    for c in filter(None, cands):
        path = shutil.which(c) if os.sep not in c else (c if os.path.isfile(c) and os.access(c, os.X_OK) else None)
        tried.append(c)
        if path:
            return os.path.abspath(path)
        if explicit:
            break
    raise EnvironmentProblem("Godot binary not found/executable (tried: %s). Pass --godot or set $GODOT." % ", ".join(tried))


def validate_project(project: str) -> Path:
    p = Path(project)
    if not p.is_dir():
        raise GodotToolError(f"project directory not found: {project}")
    if not (p / "project.godot").is_file():
        raise GodotToolError(f"{project} has no project.godot (is this the Godot project folder?)")
    return p.resolve()


def validate_scene(project: Path, scene: str) -> str:
    if not scene.startswith("res://"):
        raise GodotToolError(f"scene must start with res:// (got {scene!r})")
    rel = scene[len("res://"):]
    if not rel.endswith((".tscn", ".scn")):
        raise GodotToolError(f"scene must be a .tscn/.scn file (got {scene!r})")
    if ".." in Path(rel).parts:
        raise GodotToolError("scene path may not contain '..'")
    if not (project / rel).is_file():
        raise GodotToolError(f"scene not found in project: {scene}")
    return scene


def _check_res(value: str, what: str) -> str:
    if not re.fullmatch(r"\d{2,5}x\d{2,5}", value):
        raise GodotToolError(f"{what} must look like 1280x720 (got {value!r})")
    return value


def filter_lines(text: str, include: Optional[str] = None, exclude: Optional[str] = None,
                 head: Optional[int] = None, tail: Optional[int] = None) -> List[str]:
    """Filter log lines (include/exclude are regexes). Applied after the process exits, so Godot is never SIGPIPEd."""
    def compile_re(pat, label):
        try:
            return re.compile(pat)
        except re.error as e:
            raise GodotToolError(f"invalid {label} filter {pat!r}: {e}") from e
    lines = text.splitlines()
    if include:
        inc = compile_re(include, "include")
        lines = [ln for ln in lines if inc.search(ln)]
    if exclude:
        exc = compile_re(exclude, "exclude")
        lines = [ln for ln in lines if not exc.search(ln)]
    if head is not None:
        if head < 0:
            raise GodotToolError("head must be >= 0")
        lines = lines[:head]
    if tail is not None:
        if tail < 0:
            raise GodotToolError("tail must be >= 0")
        lines = lines[-tail:]
    return lines


def build_run_command(godot: str, project: Path, scene: Optional[str], *, xvfb: bool = False,
                      resolution: str = "1280x720", headless: bool = False,
                      rendering_driver: Optional[str] = None, quit_after: Optional[int] = None,
                      game_args: Sequence[str] = (), write_movie: Optional[str] = None,
                      fixed_fps: Optional[int] = None, window_resolution: Optional[str] = None,
                      engine_args: Sequence[str] = ()) -> List[str]:
    _check_res(resolution, "resolution")
    if quit_after is not None and quit_after <= 0:
        raise GodotToolError("--quit-after must be a positive frame count")
    if fixed_fps is not None and fixed_fps <= 0:
        raise GodotToolError("--fixed-fps must be a positive integer")
    if window_resolution:
        _check_res(window_resolution, "window-resolution")
    if write_movie is not None and (not str(write_movie).strip() or str(write_movie).endswith(("/", "\\"))):
        raise GodotToolError("--write-movie must be a file path")
    cmd: List[str] = []
    if xvfb:
        if not shutil.which("xvfb-run"):
            raise EnvironmentProblem("xvfb-run not installed (apt install xvfb) but --xvfb was requested")
        cmd += ["xvfb-run", "-a", "-s", f"-screen 0 {resolution}x24"]
    cmd.append(godot)
    if headless:
        cmd.append("--headless")
    if rendering_driver:
        cmd += ["--rendering-driver", rendering_driver]
    cmd += ["--path", str(project)]
    if write_movie:
        cmd += ["--write-movie", str(write_movie)]
    if fixed_fps is not None:
        cmd += ["--fixed-fps", str(fixed_fps)]
    if window_resolution:
        cmd += ["--resolution", window_resolution]
    if engine_args:
        cmd += list(engine_args)
    if quit_after:
        cmd += ["--quit-after", str(quit_after)]
    if scene:
        cmd.append(scene)
    if game_args:
        cmd += ["--", *game_args]
    return cmd


def build_export_command(godot: str, project: Path, preset: str, out: str, debug: bool = False) -> List[str]:
    presets = project / "export_presets.cfg"
    if not presets.is_file():
        raise GodotToolError(f"{project} has no export_presets.cfg; create export presets in the editor first")
    if not preset.strip():
        raise GodotToolError("preset name is empty")
    names = re.findall(r'^name="([^"]*)"', presets.read_text(encoding="utf-8", errors="replace"), re.M)
    if preset not in names:
        raise GodotToolError(f"export preset {preset!r} not defined; available: {', '.join(names) or '(none)'}")
    if not out or out.endswith(os.sep):
        raise GodotToolError("--out must be a file path")
    return [godot, "--headless", "--path", str(project), "--export-debug" if debug else "--export-release", preset, out]


_KV = re.compile(r'(\w+)=("[^"]*"|[^\s,]+)')


def parse_markers(text: str, markers: Sequence[str]) -> List[Dict[str, object]]:
    """Find lines starting with MARKER (or MARKER_SUFFIX) and decode their payload.

    Payload may be a JSON object (``BENCH {"fps":..}``) and/or ``key=value`` tokens.  Returns
    ``[{"marker","line","json"?,"fields"}]`` in log order.  Never raises on malformed JSON (stores ``json_error``).
    """
    out: List[Dict[str, object]] = []
    for m in markers:
        if not re.fullmatch(r"[A-Za-z0-9_]+", m):
            raise GodotToolError(f"invalid marker {m!r} (letters, digits, underscore only)")
    pat = re.compile(r"^(?:%s)(?:_\w+)?\b" % "|".join(map(re.escape, markers))) if markers else None
    if pat is None:
        return out
    for raw in text.splitlines():
        line = raw.strip()
        mt = pat.match(line)
        if not mt:
            continue
        rest = line[mt.end():].strip()
        rec: Dict[str, object] = {"marker": mt.group(0), "line": line}
        brace = rest.find("{")
        if brace != -1:
            try:
                rec["json"] = json.loads(rest[brace:])
            except json.JSONDecodeError as e:
                rec["json_error"] = str(e)
        rec["fields"] = {k: v.strip('"') for k, v in _KV.findall(rest if brace == -1 else rest[:brace])}
        out.append(rec)
    return out


def run_with_timeout(cmd: Sequence[str], timeout: float, env: Optional[Dict[str, str]] = None,
                     cwd: Optional[str] = None) -> Dict[str, object]:
    """Run, capturing merged stdout/stderr. On timeout kill the whole process group (xvfb-run spawns children)."""
    t0 = time.time()
    proc = subprocess.Popen(list(cmd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            errors="replace", env=env, cwd=cwd, start_new_session=True)
    timed_out = False
    try:
        out, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        with _suppress():
            os.killpg(proc.pid, signal.SIGTERM)
        try:
            out, _ = proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            with _suppress():
                os.killpg(proc.pid, signal.SIGKILL)
            out, _ = proc.communicate()
    return {"returncode": proc.returncode, "timed_out": timed_out, "output": out or "",
            "seconds": round(time.time() - t0, 2)}


class _suppress:
    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        return et is not None and issubclass(et, (ProcessLookupError, PermissionError))


def _env_for(lavapipe: bool, extra: Optional[Dict[str, str]] = None,
            icd: Optional[str] = None) -> Dict[str, str]:
    env = dict(os.environ)
    if lavapipe:
        path = icd or env.get("GODOT_LAVAPIPE_ICD") or LAVAPIPE_ICD
        if not os.path.isfile(path):
            raise EnvironmentProblem(f"--lavapipe requested but {path} is missing (apt install mesa-vulkan-drivers)")
        env["VK_ICD_FILENAMES"] = path
    if extra:
        for k, v in extra.items():
            if not k or any(c.isspace() or c == "=" for c in k):
                raise GodotToolError(f"invalid environment variable name {k!r}")
            env[k] = v
    return env


def doctor(godot: Optional[str] = None) -> Dict[str, object]:
    info: Dict[str, object] = {}
    try:
        g = resolve_godot(godot)
        ver = subprocess.run([g, "--version"], capture_output=True, text=True, timeout=30)
        info["godot"] = {"path": g, "version": (ver.stdout or ver.stderr).strip(), "ok": ver.returncode == 0}
    except (GodotToolError, subprocess.TimeoutExpired, OSError) as e:
        info["godot"] = {"ok": False, "error": str(e)}
    for tool in ("xvfb-run", "ffmpeg", "ffprobe"):
        info[tool] = {"ok": bool(shutil.which(tool)), "path": shutil.which(tool)}
    info["lavapipe_icd"] = {"ok": os.path.isfile(LAVAPIPE_ICD), "path": LAVAPIPE_ICD}
    info["ok"] = bool(info["godot"]["ok"])  # type: ignore[index]
    return info


def parse_env_pairs(items: Sequence[str]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for it in items:
        if "=" not in it:
            raise GodotToolError(f"--env expects NAME=VALUE, got {it!r}")
        k, v = it.split("=", 1)
        if not k or any(c.isspace() or c == "=" for c in k):
            raise GodotToolError(f"invalid environment variable name {k!r}")
        out[k] = v
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    game_args: List[str] = []
    if "--" in argv:
        i = argv.index("--")
        argv, game_args = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(prog="godot_headless", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("doctor", help="check godot/xvfb/ffmpeg/lavapipe")
    d.add_argument("--godot")
    r = sub.add_parser("run", help="run a scene")
    r.add_argument("--project", required=True)
    r.add_argument("--scene", default=None, help="res:// path; omit to run the project's main scene")
    r.add_argument("--godot")
    r.add_argument("--xvfb", action="store_true")
    r.add_argument("--resolution", default="1280x720")
    r.add_argument("--lavapipe", action="store_true", help="software Vulkan (VK_ICD_FILENAMES=lvp)")
    r.add_argument("--rendering-driver")
    r.add_argument("--headless", action="store_true")
    r.add_argument("--quit-after", type=int)
    r.add_argument("--timeout", type=float, default=600)
    r.add_argument("--marker", action="append", default=[], help="log marker to extract, e.g. BENCH (repeatable)")
    r.add_argument("--require-marker", action="store_true", help="exit 5 if no --marker line appeared")
    r.add_argument("--log", help="write the full merged log here")
    r.add_argument("--write-movie", help="Godot --write-movie path (A/V recording)")
    r.add_argument("--fixed-fps", type=int)
    r.add_argument("--window-resolution", help="Godot --resolution (e.g. 1280x720), independent of xvfb --resolution")
    r.add_argument("--env", action="append", default=[], metavar="NAME=VALUE", help="extra environment variable (repeatable)")
    r.add_argument("--filter", help="regex; print matching log lines (applied after Godot exits)")
    r.add_argument("--filter-exclude", help="regex of lines to drop")
    r.add_argument("--head", type=int, help="keep only the first N filtered lines when printing")
    r.add_argument("--tail", type=int, help="keep only the last N filtered lines when printing")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--json", action="store_true")
    e = sub.add_parser("export", help="export a preset")
    e.add_argument("--project", required=True)
    e.add_argument("--preset", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--godot")
    e.add_argument("--debug", action="store_true")
    e.add_argument("--timeout", type=float, default=1800)
    e.add_argument("--dry-run", action="store_true")
    pz = sub.add_parser("parse", help="extract markers from a saved log")
    pz.add_argument("logfile")
    pz.add_argument("--marker", action="append", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "doctor":
            info = doctor(a.godot)
            print(json.dumps(info, indent=2))
            return 0 if info["ok"] else 3
        if a.cmd == "parse":
            p = Path(a.logfile)
            if not p.is_file():
                raise GodotToolError(f"log file not found: {a.logfile}")
            print(json.dumps(parse_markers(p.read_text(errors="replace"), a.marker), indent=2))
            return 0
        if a.timeout <= 0:
            raise GodotToolError("--timeout must be > 0")
        project = validate_project(a.project)
        godot = resolve_godot(a.godot)
        if a.cmd == "run":
            scene = validate_scene(project, a.scene) if a.scene else None
            extra_env = parse_env_pairs(getattr(a, "env", []) or [])
            cmd = build_run_command(godot, project, scene, xvfb=a.xvfb, resolution=a.resolution, headless=a.headless,
                                    rendering_driver=a.rendering_driver, quit_after=a.quit_after, game_args=game_args,
                                    write_movie=getattr(a, "write_movie", None),
                                    fixed_fps=getattr(a, "fixed_fps", None),
                                    window_resolution=getattr(a, "window_resolution", None))
            env = _env_for(a.lavapipe, extra=extra_env)
            if a.write_movie and not a.dry_run:
                Path(a.write_movie).parent.mkdir(parents=True, exist_ok=True)
        else:
            if game_args:
                raise GodotToolError("game args (after --) are not supported for export")
            outp = Path(a.out)
            cmd = build_export_command(godot, project, a.preset, a.out, a.debug)
            env = None
            if not a.dry_run:
                outp.parent.mkdir(parents=True, exist_ok=True)
        if a.dry_run:
            print(" ".join(shlex.quote(c) for c in cmd))
            return 0
        res = run_with_timeout(cmd, a.timeout, env=env, cwd=str(project))
        if getattr(a, "log", None):
            Path(a.log).parent.mkdir(parents=True, exist_ok=True)
            Path(a.log).write_text(res["output"])  # type: ignore[arg-type]
        markers = parse_markers(res["output"], getattr(a, "marker", []) or [])  # type: ignore[arg-type]
        summary = {"returncode": res["returncode"], "timed_out": res["timed_out"], "seconds": res["seconds"],
                   "markers": markers}
        if a.cmd == "export":
            summary["output_exists"] = Path(a.out).exists()
        filtered = None
        if a.cmd == "run" and (getattr(a, "filter", None) or getattr(a, "filter_exclude", None)
                               or getattr(a, "head", None) is not None or getattr(a, "tail", None) is not None):
            filtered = filter_lines(res["output"], include=a.filter, exclude=a.filter_exclude,
                                    head=a.head, tail=a.tail)
            summary["filtered"] = filtered
        if getattr(a, "json", False):
            print(json.dumps(summary, indent=2))
        else:
            if filtered is not None:
                print("\n".join(filtered))
            else:
                for m in markers:
                    print(m["line"])
            print(f"[godot_headless] exit={res['returncode']} timed_out={res['timed_out']} seconds={res['seconds']}",
                  file=sys.stderr)
        if res["timed_out"]:
            return 124
        if res["returncode"] != 0:
            return 1
        if a.cmd == "export" and not Path(a.out).exists():
            print("godot_headless: export exited 0 but output file is missing", file=sys.stderr)
            return 1
        if getattr(a, "require_marker", False) and a.marker and not markers:
            return 5
        return 0
    except GodotToolError as ex:
        print(f"godot_headless: error: {ex}", file=sys.stderr)
        return ex.exit_code


if __name__ == "__main__":
    sys.exit(main())
