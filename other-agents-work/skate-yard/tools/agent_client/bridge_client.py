"""Tiny standard-library client for the White Hat, Black Tricks agent bridge.

Usage as a library:
    from bridge_client import Bridge, launch
    proc = launch(port=8765, fast=True, log="/tmp/run.jsonl")
    b = Bridge(port=8765); b.call("reset", seed=1, start="day1")
Protocol: docs/design/agent_bridge.md (NDJSON over TCP on 127.0.0.1, lock-step).
"""
import json
import os
import socket
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SLICE = os.path.abspath(os.path.join(HERE, "..", ".."))
GODOT = os.environ.get("GODOT_BIN", "/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64")


def launch(port=8765, fast=True, log=None, seed=None, stdout_path=None, extra=()):
    """Start Godot with the bridge on. Output goes to a log file (never a pipe)."""
    args = [GODOT, "--path", SLICE]
    if fast:
        args += ["--headless", "--fixed-fps", "60"]
    args += ["--", "--agent-bridge", "--port", str(port)]
    if fast:
        args.append("--agent-fast")
    if log:
        args += ["--agent-log", log]
    if seed is not None:
        args += ["--agent-seed", str(seed)]
    args += list(extra)
    out = open(stdout_path or os.devnull, "w")
    env = dict(os.environ)
    return subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT, env=env, start_new_session=True)


class BridgeError(Exception):
    pass


class Bridge:
    def __init__(self, port=8765, host="127.0.0.1", connect_timeout=180.0):
        deadline = time.time() + connect_timeout
        last = None
        while time.time() < deadline:
            try:
                self.sock = socket.create_connection((host, port), timeout=5)
                break
            except OSError as e:
                last = e
                time.sleep(0.5)
        else:
            raise BridgeError("could not connect to %s:%d (%s)" % (host, port, last))
        self.sock.settimeout(None)
        self.f = self.sock.makefile("rwb")
        self.last = None

    def call(self, action, **kw):
        req = dict(kw)
        req["action"] = action
        self.f.write((json.dumps(req) + "\n").encode())
        self.f.flush()
        line = self.f.readline()
        if not line:
            raise BridgeError("bridge closed the connection")
        self.last = json.loads(line)
        return self.last

    def raw(self, text):
        self.f.write((text + "\n").encode())
        self.f.flush()
        return json.loads(self.f.readline())

    def close(self):
        try:
            self.f.close()
            self.sock.close()
        except OSError:
            pass
