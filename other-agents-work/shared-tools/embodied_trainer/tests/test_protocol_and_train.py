import csv
import json
import os
import socket
import struct

import numpy as np
import pytest

import protocol
import train
from fake_godot import ACT, OBS, FakeArena


def test_frame_round_trip():
    a, b = socket.socketpair()
    a.sendall(protocol.encode_frame({"cmd": "x", "v": [1, 2.5]}))
    assert protocol.read_frame(b) == {"cmd": "x", "v": [1, 2.5]}
    a.sendall(struct.pack("<I", 0))
    with pytest.raises(protocol.ProtocolError):
        protocol.read_frame(b)
    a.close()
    with pytest.raises(protocol.ProtocolError):
        protocol.read_frame(b)


def test_b64_float32():
    x = np.array([[1.5, -2.25], [3.0, 1e-3]])
    y = protocol.b64_f32(protocol.f32_b64(x))
    assert y.dtype == np.float64 and np.allclose(y, x.ravel(), atol=1e-7)


def test_arena_reset_step_shapes_and_errors():
    env = FakeArena(n=4).start()
    try:
        obs, ex = env.reset("quadruped", [1, 2, 3, 4])
        assert obs.shape == (4, OBS) and ex.shape[0] == 4
        obs, ex = env.step(np.ones((4, ACT)))
        assert np.allclose(env.extra(ex, "com_z"), 0.01)
        with pytest.raises(protocol.ProtocolError):
            env.call({"cmd": "nope"})
        with pytest.raises(protocol.ProtocolError):
            env.call({"cmd": "step", "actions_b64": protocol.f32_b64(np.zeros(3))})
    finally:
        env.close()


def test_godot_busy_wait(monkeypatch):
    monkeypatch.setattr(protocol, "godot_busy", lambda: ["123 Godot_v4 --path other"])
    monkeypatch.setattr(protocol.time, "sleep", lambda s: None)
    assert protocol.wait_godot_idle(max_s=0.01) is False
    monkeypatch.setattr(protocol, "godot_busy", lambda: [])
    assert protocol.wait_godot_idle(max_s=5, quiet_s=4) is True


def test_scratch_project_links(tmp_path):
    p = protocol.write_scratch_project(str(tmp_path / "proj"), with_ide=True, engine="Jolt Physics")
    text = open(os.path.join(p, "project.godot")).read()
    assert '3d/physics_engine="Jolt Physics"' in text
    g = protocol.write_scratch_project(str(tmp_path / "gp"), engine="DEFAULT")
    assert "physics_engine" not in open(os.path.join(g, "project.godot")).read()   # same default engine as godot_slice
    assert os.path.islink(os.path.join(p, "addons", "embodied_body"))
    assert os.path.islink(os.path.join(p, "addons", "ingame_ide"))
    assert os.path.exists(os.path.join(p, "out", ".gdignore"))


def test_train_end_to_end_and_resume(tmp_path, monkeypatch):
    monkeypatch.setattr(protocol, "GodotArena", lambda n, **kw: FakeArena(n=n))
    out = str(tmp_path / "run")
    assert train.main(["--stage", "crawl", "--gens", "6", "--bodies", "9", "--seconds", "0.5", "--hidden", "4", "--out", out,
                       "--checkpoint-every", "3"]) == 0
    rows = list(csv.DictReader(open(os.path.join(out, "log.csv"))))
    assert len(rows) == 6 and int(rows[-1]["gen"]) == 6
    for f in ("checkpoint.json", "policy_latest.json", "policy_best.json"):
        assert os.path.exists(os.path.join(out, f))
    pj = json.load(open(os.path.join(out, "policy_best.json")))
    assert pj["format"] == "embodied-policy/1" and pj["stage"] == "crawl" and pj["pose"] == "quadruped"
    assert len(pj["obs_mean"]) == OBS and len(pj["cpg"]["amp"]) == ACT
    assert train.main(["--stage", "crawl", "--gens", "4", "--bodies", "9", "--seconds", "0.5", "--hidden", "4", "--out", out,
                       "--resume"]) == 0
    rows = list(csv.DictReader(open(os.path.join(out, "log.csv"))))
    assert len(rows) == 10 and int(rows[-1]["gen"]) == 10
    ck = json.load(open(os.path.join(out, "checkpoint.json")))
    assert ck["es"]["gen"] == 10


def test_es_learns_the_fake_task(tmp_path, monkeypatch):
    """On the fake world, moving forward = action[0] > 0: ES should find it in a few generations."""
    monkeypatch.setattr(protocol, "GodotArena", lambda n, **kw: FakeArena(n=n))
    out = str(tmp_path / "learn")
    train.main(["--stage", "crawl", "--gens", "25", "--bodies", "17", "--seconds", "1.0", "--hidden", "4", "--sigma", "0.2",
                "--lr", "0.1", "--out", out])
    rows = list(csv.DictReader(open(os.path.join(out, "log.csv"))))
    first = np.mean([float(r["center_progress_m"]) for r in rows[:3]])
    last = np.mean([float(r["center_progress_m"]) for r in rows[-3:]])
    assert last > first + 0.05


def test_init_from_previous_stage(tmp_path, monkeypatch):
    monkeypatch.setattr(protocol, "GodotArena", lambda n, **kw: FakeArena(n=n))
    a = str(tmp_path / "a")
    train.main(["--stage", "stand", "--gens", "2", "--bodies", "5", "--seconds", "0.3", "--hidden", "4", "--out", a])
    b = str(tmp_path / "b")
    assert train.main(["--stage", "walk", "--gens", "2", "--bodies", "5", "--seconds", "0.3", "--hidden", "4", "--out", b,
                       "--init-from", os.path.join(a, "policy_latest.json")]) == 0


def test_center_evals_and_set_lr(tmp_path, monkeypatch):
    """--center-evals K runs K copies of the centre on different seeds; arena size = 2*pairs + K."""
    sizes = []

    def make(n, **kw):
        sizes.append(n)
        return FakeArena(n=n)
    monkeypatch.setattr(protocol, "GodotArena", make)
    out = str(tmp_path / "ce")
    assert train.main(["--stage", "crawl", "--gens", "3", "--bodies", "12", "--center-evals", "4", "--seconds", "0.3",
                       "--hidden", "4", "--out", out, "--checkpoint-every", "1"]) == 0
    assert sizes[-1] == 12  # 4 pairs + 4 centre copies
    ck = json.load(open(os.path.join(out, "checkpoint.json")))
    assert ck["es"]["pairs"] == 4
    assert train.main(["--stage", "crawl", "--gens", "1", "--bodies", "12", "--center-evals", "4", "--seconds", "0.3",
                       "--hidden", "4", "--out", out, "--resume", "--set-lr", "0.005"]) == 0
    ck = json.load(open(os.path.join(out, "checkpoint.json")))
    assert abs(ck["es"]["lr"] - 0.005) < 1e-12


def test_pushes_and_puppet_assist_fade_to_zero(tmp_path, monkeypatch):
    arenas = []

    def mk(n, **kw):
        arenas.append(FakeArena(n=n))
        return arenas[-1]

    monkeypatch.setattr(protocol, "GodotArena", mk)
    out = str(tmp_path / "p")
    assert train.main(["--stage", "stand", "--gens", "4", "--bodies", "5", "--seconds", "3.0", "--hidden", "4",
                       "--push-ns", "10", "--push-every", "1.0", "--puppet", "200", "--puppet-fade", "0.5", "--out", out]) == 0
    seen = arenas[0]._fake.seen
    pushes = [m for m in seen if m.get("cmd") == "push"]
    assert len(pushes) == 4 * 2                          # shoves at t=1 s and 2 s, every generation
    assert all(5.0 - 1e-6 <= np.hypot(m["impulse"][0], m["impulse"][2]) <= 10.0 + 1e-6 for m in pushes)
    assist = [m["props"]["puppet_assist"] for m in seen if m.get("cmd") == "configure" and "puppet_assist" in m.get("props", {})]
    assert assist[0] == 200.0 and assist[-1] == 0.0      # training assist fades out before training ends
    assert all(a >= b for a, b in zip(assist, assist[1:]))
