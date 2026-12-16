"""Launch the real game's AgentBridge from a throw-away COPY of godot_slice (never from the live project).

Same safety idea as tests/controls_regression/run_on_snapshot.sh: copy -> refresh the class cache with ``--import`` -> run the copy.
Refuses to start while another Godot process is running (Gamer Grok may be building) unless ``force``.
"""
from __future__ import annotations

import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import List, Optional

SHARED_TOOLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SHARED_TOOLS / "godot_headless"))
import godot_headless as gh  # noqa: E402

DEFAULT_PROJECT = "/workspace/college-hacker-game/godot_slice"


class GameError(Exception):
    """Environment problem (CLI exit 3): no Godot, Godot busy, bridge never came up."""


def godot_busy() -> str:
    try:
        out = subprocess.run(["pgrep", "-a", "godot"], capture_output=True, text=True, timeout=5).stdout
    except Exception:       # noqa: BLE001
        return ""
    me = str(os.getpid())
    return "\n".join(l for l in out.splitlines() if l.strip() and l.split()[0] != me)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class GameSession:
    def __init__(self, project: str = DEFAULT_PROJECT, *, godot: Optional[str] = None, work_root: Optional[str] = None, render: bool = False,
                 port: int = 0, seed: int = 1, startup_timeout: float = 240.0, force: bool = False, keep: bool = False,
                 log_dir: Optional[str] = None, extra_game_args: Optional[List[str]] = None):
        self.project, self.render, self.seed, self.force, self.keep = Path(project).resolve(), render, seed, force, keep
        self.startup_timeout = startup_timeout
        try:
            self.godot = gh.resolve_godot(godot)
        except Exception as e:       # noqa: BLE001
            raise GameError(str(e))
        self._own_root = work_root is None
        self.work_root = Path(work_root or tempfile.mkdtemp(prefix="llm_playtest_snap_")).resolve()
        self.log_dir = Path(log_dir).resolve() if log_dir else self.work_root
        self.port = port or free_port()
        self.extra = list(extra_game_args or [])
        self.proc: Optional[subprocess.Popen] = None
        self.snapshot_dir = self.work_root / "godot_slice"
        self.log_path = self.log_dir / "godot_bridge.log"
        self.bridge_log = self.log_dir / "agent_steps.jsonl"
        self.setup_s = 0.0

    def start(self) -> "GameSession":
        try:
            return self._start()
        except BaseException:
            self.stop()
            raise

    def _start(self) -> "GameSession":
        t0 = time.time()
        if not (self.project / "project.godot").is_file():
            raise GameError(f"{self.project} is not a Godot project")
        if not self.force:
            busy = godot_busy()
            if busy:
                raise GameError("another Godot process is running (" + busy.splitlines()[0][:100] + "); wait for it or pass --force-busy")
        self.log_dir.mkdir(parents=True, exist_ok=True)
        if self.snapshot_dir.exists():
            shutil.rmtree(self.snapshot_dir)
        shutil.copytree(self.project, self.snapshot_dir, symlinks=True, ignore=shutil.ignore_patterns("logs"))
        imp = gh.run_with_timeout([self.godot, "--headless", "--path", str(self.snapshot_dir), "--import"], 300)
        (self.log_dir / "godot_import.log").write_text(imp["output"][-20000:], encoding="utf-8")
        gargs = ["--agent-bridge", "--port", str(self.port), "--agent-seed", str(self.seed), "--agent-log", str(self.bridge_log)]
        if not self.render:
            gargs.append("--agent-fast")
        gargs += self.extra
        try:
            cmd = gh.build_run_command(self.godot, self.snapshot_dir, None, xvfb=self.render, headless=not self.render,
                                       fixed_fps=60, game_args=gargs)
            env = gh._env_for(self.render)
        except Exception as e:       # noqa: BLE001
            raise GameError(str(e))
        logf = open(self.log_path, "w")
        self.proc = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        deadline = time.time() + self.startup_timeout
        while time.time() < deadline:
            txt = self.log_path.read_text(errors="replace") if self.log_path.exists() else ""
            if "AGENT_BRIDGE_READY" in txt:
                self.setup_s = round(time.time() - t0, 1)
                return self
            if "AGENT_BRIDGE_LISTEN_FAILED" in txt or self.proc.poll() is not None:
                break
            time.sleep(0.5)
        tail = "\n".join((self.log_path.read_text(errors="replace") if self.log_path.exists() else "").splitlines()[-8:])
        self.stop()
        raise GameError("the game's AgentBridge did not come up:\n" + tail)

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGTERM)
                self.proc.wait(timeout=8)
            except Exception:       # noqa: BLE001
                try:
                    os.killpg(self.proc.pid, signal.SIGKILL)
                except Exception:   # noqa: BLE001
                    pass
        if not self.keep and self.snapshot_dir.exists():
            shutil.rmtree(self.snapshot_dir, ignore_errors=True)
        if not self.keep and self._own_root:          # the temp dir this session created (logs went to --out-dir)
            if self.log_dir.resolve() != self.work_root:
                shutil.rmtree(self.work_root, ignore_errors=True)

    def __enter__(self) -> "GameSession":
        return self.start()

    def __exit__(self, *a) -> None:
        self.stop()
