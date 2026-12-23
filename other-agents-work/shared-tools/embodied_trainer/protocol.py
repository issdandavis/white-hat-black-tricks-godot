"""Lock-step client for the embodied_body training server (MIT, original).

One headless Godot process holds N physics bodies; this module launches it (or connects to one) and talks the
"embodied-train/1" protocol: 4-byte little-endian length + UTF-8 JSON, float arrays as base64 float32.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import threading
import time

import numpy as np

PROTOCOL = "embodied-train/1"
GODOT = os.environ.get("EMBODIED_GODOT", "/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64")
GAME = "/workspace/college-hacker-game"
TOOL = os.path.join(GAME, "tools", "embodied_body_godot")
SCRATCH = os.environ.get("EMBODIED_SCRATCH", "/workspace/embodied-body-check")
# Physics engine of the scratch project: "Jolt Physics" (default since Dec 17 2026) or "DEFAULT" (= GodotPhysics3D, what
# godot_slice uses today). The game project itself is never touched.
ENGINE = os.environ.get("EMBODIED_ENGINE", "Jolt Physics")
# Jolt solver settings for the scratch project (also recommended for the game if it switches). Default penetration slop
# (2 cm) let a still body sink into the floor at the heel and rock backwards.
JOLT_SETTINGS = {"jolt_physics_3d/simulation/penetration_slop": "0.002",
                 "jolt_physics_3d/simulation/position_steps": "8",
                 # 30 velocity steps (default 10): a locked statue rocked itself over with 10, stands 30 s+ with 30
                 "jolt_physics_3d/simulation/velocity_steps": "30"}
MAX_FRAME = 64 * 1024 * 1024


class ProtocolError(RuntimeError):
    pass


def encode_frame(obj: dict) -> bytes:
    b = json.dumps(obj, separators=(",", ":")).encode("utf-8")
    return struct.pack("<I", len(b)) + b


def f32_b64(a) -> str:
    return base64.b64encode(np.ascontiguousarray(a, dtype="<f4").tobytes()).decode("ascii")


def b64_f32(s: str) -> np.ndarray:
    return np.frombuffer(base64.b64decode(s), dtype="<f4").astype(np.float64)


def recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(min(1 << 20, n - len(buf)))
        if not chunk:
            raise ProtocolError("connection closed by Godot")
        buf += chunk
    return bytes(buf)


def read_frame(sock: socket.socket) -> dict:
    (n,) = struct.unpack("<I", recv_exact(sock, 4))
    if n <= 0 or n > MAX_FRAME:
        raise ProtocolError("bad frame length %d" % n)
    return json.loads(recv_exact(sock, n).decode("utf-8"))


def godot_busy() -> list[str]:
    """Other Godot engine processes on this box (one Godot at a time is the house rule)."""
    r = subprocess.run(["pgrep", "-af", "Godot_v"], capture_output=True, text=True)
    return [l for l in r.stdout.splitlines() if "pgrep" not in l]


def wait_godot_idle(max_s: float = 600.0, quiet_s: float = 6.0) -> bool:
    end = time.time() + max_s
    quiet = 0.0
    while time.time() < end:
        if godot_busy():
            quiet = 0.0
        else:
            quiet += 2.0
            if quiet >= quiet_s:
                return True
        time.sleep(2.0)
    return not godot_busy()


def write_scratch_project(path: str = SCRATCH, with_ide: bool = False, engine: str | None = None) -> str:
    """Scratch Godot project (never the game) with the addon, runner, demo and tests linked in. Physics engine is left
    at the Godot default, exactly like godot_slice/project.godot (which does not set one)."""
    os.makedirs(os.path.join(path, "addons"), exist_ok=True)
    engine = ENGINE if engine is None else engine
    eng_line = "" if engine in ("", "DEFAULT", "GodotPhysics3D") else '3d/physics_engine="%s"\n' % engine
    if "jolt" in engine.lower():
        eng_line += "".join("%s=%s\n" % kv for kv in JOLT_SETTINGS.items())
    with open(os.path.join(path, "project.godot"), "w") as f:
        f.write('; Scratch project for tools/embodied_body_godot (generated). Not the game.\nconfig_version=5\n\n'
                '[application]\nconfig/name="embodied-body-check"\nrun/main_scene="res://embodied_demo/demo.tscn"\n'
                'config/features=PackedStringArray("4.7", "Forward Plus")\n\n[display]\nwindow/size/viewport_width=1280\n'
                'window/size/viewport_height=720\n\n[physics]\n\n3d/default_gravity=9.81\n' + eng_line + '\n'
                '[rendering]\nrendering_device/driver="vulkan"\nanti_aliasing/quality/msaa_3d=2\n')
    links = {"addons/embodied_body": os.path.join(TOOL, "addon", "embodied_body"),
             "embodied_runner": os.path.join(TOOL, "runner"), "embodied_demo": os.path.join(TOOL, "demo"),
             "embodied_tests": os.path.join(TOOL, "tests")}
    if with_ide:
        links["addons/ingame_ide"] = os.path.join(GAME, "tools", "ingame_ide_godot", "addon", "ingame_ide")
    for rel, target in links.items():
        p = os.path.join(path, rel)
        if os.path.islink(p):
            os.unlink(p)
        if not os.path.exists(p):
            os.symlink(target, p)
    out = os.path.join(path, "out")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, ".gdignore"), "w").close()
    return path


class GodotArena:
    """A running headless Godot arena with n bodies.

    env = GodotArena(n=32).start(); obs, ex = env.reset("quadruped", seeds); obs, ex = env.step(actions)
    obs: (n, obs_dim) float64; ex: (n, len(extra_names)); actions: (n, act_dim) in -1..1.
    """

    def __init__(self, n: int = 16, spacing: float = 4.0, project: str = SCRATCH, godot: str = GODOT,
                 wait_idle_s: float = 600.0, log_path: str | None = None, timeout_s: float = 120.0):
        self.n, self.spacing, self.project, self.godot = n, spacing, project, godot
        self.wait_idle_s, self.timeout_s = wait_idle_s, timeout_s
        self.log_path = log_path or os.path.join(project, "out", "train_godot.log")
        self.proc: subprocess.Popen | None = None
        self.sock: socket.socket | None = None
        self.info: dict = {}
        self._log_lines: list[str] = []

    # -- lifecycle -------------------------------------------------------------------------------------------------
    def start(self, import_first: bool = True) -> "GodotArena":
        if not os.path.exists(self.godot):
            raise ProtocolError("no Godot binary at %s" % self.godot)
        if not wait_godot_idle(self.wait_idle_s):
            raise ProtocolError("another Godot is running: %s" % "; ".join(godot_busy()))
        write_scratch_project(self.project)
        if import_first and not os.path.isdir(os.path.join(self.project, ".godot")):
            subprocess.run([self.godot, "--headless", "--path", self.project, "--import"], capture_output=True, timeout=600)
        cmd = [self.godot, "--headless", "--fixed-fps", "60", "--path", self.project, "res://embodied_runner/train_runner.tscn",
               "--", "--port=0", "--bodies=%d" % self.n, "--spacing=%g" % self.spacing]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        port = None
        t0 = time.time()
        while time.time() - t0 < self.timeout_s:
            line = self.proc.stdout.readline()
            if not line:
                if self.proc.poll() is not None:
                    break
                continue
            self._log_lines.append(line)
            if line.startswith("EMB_READY "):
                port = json.loads(line[len("EMB_READY "):])["port"]
                break
        if port is None:
            self.close()
            raise ProtocolError("Godot did not report EMB_READY:\n" + "".join(self._log_lines[-40:]))
        threading.Thread(target=self._drain, daemon=True).start()
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=self.timeout_s)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.info = self.call({"cmd": "hello"})
        if self.info.get("protocol") != PROTOCOL:
            raise ProtocolError("protocol mismatch: %r" % self.info.get("protocol"))
        return self

    def _drain(self):
        try:
            with open(self.log_path, "w") as f:
                for l in self._log_lines:
                    f.write(l)
                for line in self.proc.stdout:
                    f.write(line)
        except Exception:
            pass

    def close(self):
        if self.sock is not None:
            try:
                self.sock.sendall(encode_frame({"cmd": "quit"}))
            except OSError:
                pass
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None
        if self.proc is not None:
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=10)
            self.proc = None

    def __enter__(self):
        return self.start() if self.proc is None else self

    def __exit__(self, *a):
        self.close()

    # -- protocol --------------------------------------------------------------------------------------------------
    def call(self, msg: dict) -> dict:
        if self.sock is None:
            raise ProtocolError("not connected")
        self.sock.sendall(encode_frame(msg))
        r = read_frame(self.sock)
        if not r.get("ok", False):
            raise ProtocolError("%s: %s" % (r.get("error"), r.get("detail")))
        return r

    @property
    def obs_dim(self) -> int:
        return int(self.info["obs_dim"])

    @property
    def act_dim(self) -> int:
        return int(self.info["act_dim"])

    def extra(self, ex: np.ndarray, name: str) -> np.ndarray:
        return ex[:, self.info["extra_names"].index(name)]

    def _unpack(self, r: dict):
        obs = b64_f32(r["obs_b64"]).reshape(self.n, -1)
        ex = b64_f32(r["extras_b64"]).reshape(self.n, -1)
        return obs, ex

    def reset(self, pose: str, seeds=None, noise: float = 0.0):
        seeds = list(range(self.n)) if seeds is None else [int(s) for s in seeds]
        return self._unpack(self.call({"cmd": "reset", "pose": pose, "seeds": seeds, "noise": float(noise)}))

    def step(self, actions: np.ndarray, mode: str = "target", repeat: int | None = None):
        a = np.asarray(actions, dtype=np.float64)
        tg_n = int(self.info.get("tendon_group_count", 0))
        if a.size == self.n * self.act_dim:
            a = a.reshape(self.n, self.act_dim)
        elif tg_n > 0 and a.size == self.n * (self.act_dim + tg_n):
            a = a.reshape(self.n, self.act_dim + tg_n)
        else:
            a = a.reshape(self.n, self.act_dim)
        msg = {"cmd": "step", "actions_b64": f32_b64(a), "mode": mode}
        if repeat is not None:
            msg["repeat"] = int(repeat)
        return self._unpack(self.call(msg))

    def observe(self):
        return self._unpack(self.call({"cmd": "observe"}))

    def set_policy(self, policy: dict | None, enabled: bool = True):
        return self.call({"cmd": "set_policy", "policy": policy, "enabled": enabled})

    def run(self, ticks: int):
        return self._unpack(self.call({"cmd": "run", "ticks": int(ticks)}))

    def policy_forward(self, policy: dict, obs: np.ndarray, t) -> np.ndarray:
        r = self.call({"cmd": "policy_forward", "policy": policy, "obs_b64": f32_b64(obs), "t": [float(x) for x in t]})
        return np.asarray(r["actions"], dtype=np.float64).reshape(len(t), -1)
