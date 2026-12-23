"""A tiny fake of the embodied-train/1 server (TCP, same framing) and a fake arena for trainer tests. Stdlib + numpy."""
from __future__ import annotations

import socket
import struct
import threading

import numpy as np

import protocol

EXTRA = ["com_x", "com_y", "com_z", "com_vx", "com_vy", "com_vz", "head_y", "pelvis_y", "chest_up", "spine_up", "energy_step",
         "energy_total", "fallen", "trunk_contact", "n_support", "max_limit_violation"]
OBS, ACT = 8, 3


def info(n):
    return {"ok": True, "protocol": protocol.PROTOCOL, "bodies": n, "obs_dim": OBS, "act_dim": ACT, "dof_names": ["a", "b", "c"],
            "lo": [-1.0] * ACT, "hi": [1.0] * ACT, "obs_names": ["o%d" % i for i in range(OBS)], "extra_names": EXTRA,
            "poses": {p: [0.0] * ACT for p in ("stand", "supine", "prone", "quadruped")}, "physics_hz": 60, "action_repeat": 2,
            "engine": "fake", "godot": "fake", "mass": 68.6}


class FakeWorld:
    """Bodies move forward (+z) by the mean of action[0]; chest_up follows -action[1]."""

    def __init__(self, n):
        self.n = n
        self.reset()

    def reset(self, seeds=None):
        self.z = np.zeros(self.n)
        self.chest = -np.ones(self.n)
        self.t = 0
        self.energy = np.zeros(self.n)
        return self.obs()

    def step(self, a):
        a = np.clip(a.reshape(self.n, ACT), -1, 1)
        self.z += 0.01 * a[:, 0]
        self.chest = np.clip(self.chest - 0.05 * a[:, 1], -1, 1)
        self.energy += np.abs(a).sum(1)
        self.t += 1
        return self.obs()

    def obs(self):
        o = np.zeros((self.n, OBS))
        o[:, 0] = self.z
        o[:, 1] = self.chest
        o[:, 2] = np.sin(self.t * 0.1)
        e = np.zeros((self.n, len(EXTRA)))
        e[:, EXTRA.index("com_z")] = self.z
        e[:, EXTRA.index("chest_up")] = self.chest
        e[:, EXTRA.index("head_y")] = 1.6
        e[:, EXTRA.index("spine_up")] = 1.0
        e[:, EXTRA.index("energy_total")] = self.energy
        return o, e


class FakeServer:
    def __init__(self, n=4):
        self.n = n
        self.world = FakeWorld(n)
        self.srv = socket.socket()
        self.srv.bind(("127.0.0.1", 0))
        self.srv.listen(1)
        self.port = self.srv.getsockname()[1]
        self.seen = []
        threading.Thread(target=self._serve, daemon=True).start()

    def _reply(self, conn, d):
        conn.sendall(protocol.encode_frame(d))

    def _obs(self, oe):
        o, e = oe
        return {"ok": True, "tick": self.world.t, "obs_b64": protocol.f32_b64(o), "extras_b64": protocol.f32_b64(e)}

    def _serve(self):
        conn, _ = self.srv.accept()
        while True:
            try:
                msg = protocol.read_frame(conn)
            except Exception:
                return
            self.seen.append(msg)
            cmd = msg.get("cmd")
            if cmd == "hello":
                self._reply(conn, info(self.n))
            elif cmd == "reset":
                self._reply(conn, self._obs(self.world.reset(msg.get("seeds"))))
            elif cmd == "step":
                a = protocol.b64_f32(msg["actions_b64"])
                if a.size != self.n * ACT:
                    self._reply(conn, {"ok": False, "error": "bad_actions", "detail": "size"})
                    continue
                self._reply(conn, self._obs(self.world.step(a)))
            elif cmd in ("push", "configure"):
                self._reply(conn, {"ok": True})
            elif cmd == "quit":
                self._reply(conn, {"ok": True})
                return
            else:
                self._reply(conn, {"ok": False, "error": "unknown_cmd", "detail": cmd})


class FakeArena(protocol.GodotArena):
    """GodotArena that talks to FakeServer instead of launching Godot."""

    def __init__(self, n=4, **kw):
        super().__init__(n=n, project="/nonexistent")
        self._fake = FakeServer(n)

    def start(self, import_first=True):
        self.sock = socket.create_connection(("127.0.0.1", self._fake.port), timeout=10)
        self.info = self.call({"cmd": "hello"})
        return self

    def close(self):
        if self.sock is not None:
            try:
                self.sock.sendall(protocol.encode_frame({"cmd": "quit"}))
                self.sock.close()
            except OSError:
                pass
            self.sock = None
