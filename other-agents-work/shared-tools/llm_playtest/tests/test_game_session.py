"""GameSession with a fake Godot binary (a shell script that serves the fake bridge): no engine needed."""
import hashlib
import os
import stat
import sys
from pathlib import Path

import pytest

from conftest import TOOL
from llmplay import game
from llmplay.bridge import BridgeClient


def tree_hash(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(root)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()


@pytest.fixture
def fake_godot(tmp_path):
    log = tmp_path / "godot_calls.log"
    sh = tmp_path / "godot"
    sh.write_text(f"""#!/usr/bin/env bash
echo "$@" >> {log}
if [[ " $* " == *" --import "* ]]; then echo imported; exit 0; fi
port=0; prev=""
for a in "$@"; do [ "$prev" = "--port" ] && port=$a; prev=$a; done
exec {sys.executable} -c "import sys; sys.path.insert(0, '{TOOL}'); from llmplay.fakebridge import main; sys.argv=['x','--port','$port']; main()"
""")
    sh.chmod(sh.stat().st_mode | stat.S_IEXEC)
    return sh, log


@pytest.fixture
def project(tmp_path):
    p = tmp_path / "proj"
    (p / "scripts").mkdir(parents=True)
    (p / "project.godot").write_text("config_version=5\n")
    (p / "scripts" / "a.gd").write_text("extends Node\n")
    (p / "logs").mkdir()
    (p / "logs" / "big.log").write_text("x")
    return p


def test_snapshot_runs_the_copy_and_never_touches_the_project(project, fake_godot, monkeypatch, tmp_path):
    sh, log = fake_godot
    monkeypatch.setattr(game, "godot_busy", lambda: "")
    before = tree_hash(project)
    s = game.GameSession(str(project), godot=str(sh), work_root=str(tmp_path / "work"), seed=5, startup_timeout=20).start()
    try:
        snap = Path(s.snapshot_dir)
        assert (snap / "project.godot").is_file() and not (snap / "logs").exists()
        calls = log.read_text()
        assert f"--path {snap} --import" in calls or ("--import" in calls and str(snap) in calls)
        assert str(project) not in calls
        for flag in ("--headless", "--fixed-fps 60", "--agent-bridge", f"--port {s.port}", "--agent-fast", "--agent-seed 5", "--agent-log"):
            assert flag in calls, flag
        with BridgeClient("127.0.0.1", s.port, connect_timeout=5) as b:
            assert b.hello()["result"]["protocol"] == "wbt-agent/1"
            b.call("quit")
    finally:
        s.stop()
    assert not snap.exists()
    assert tree_hash(project) == before


def test_render_mode_uses_xvfb_and_drops_agent_fast(project, fake_godot, monkeypatch, tmp_path):
    sh, log = fake_godot
    monkeypatch.setattr(game, "godot_busy", lambda: "")
    captured = {}
    orig = game.gh.build_run_command

    def spy(*a, **k):
        cmd = orig(*a, **k)
        captured["cmd"], captured["k"] = cmd, k
        return cmd
    monkeypatch.setattr(game.gh, "build_run_command", spy)
    monkeypatch.setattr(game.gh, "_env_for", lambda lavapipe, *a, **k: dict(os.environ))
    monkeypatch.setattr(game.shutil, "which", lambda n: "/usr/bin/" + n)
    monkeypatch.setattr(game.gh, "run_with_timeout", lambda *a, **k: {"output": "", "returncode": 0, "timed_out": False, "seconds": 0})
    s = game.GameSession(str(project), godot=str(sh), work_root=str(tmp_path / "w"), render=True)
    # do not actually start xvfb: only check the command that would run
    monkeypatch.setattr(game.subprocess, "Popen", lambda cmd, **kw: (_ for _ in ()).throw(RuntimeError("stop here")))
    with pytest.raises(RuntimeError):
        s.start()
    assert captured["cmd"][0] == "xvfb-run" and "--headless" not in captured["cmd"] and "--agent-fast" not in captured["cmd"]
    assert captured["k"]["xvfb"] is True and captured["k"]["headless"] is False


def test_refuses_when_another_godot_is_running(project, fake_godot, monkeypatch, tmp_path):
    sh, _ = fake_godot
    monkeypatch.setattr(game, "godot_busy", lambda: "1234 /usr/bin/godot --path /workspace/college-hacker-game/godot_slice")
    with pytest.raises(game.GameError) as e:
        game.GameSession(str(project), godot=str(sh), work_root=str(tmp_path / "w")).start()
    assert "another Godot" in str(e.value)
    assert not (tmp_path / "w" / "godot_slice").exists()
    s = game.GameSession(str(project), godot=str(sh), work_root=str(tmp_path / "w2"), force=True, startup_timeout=20).start()
    s.stop()


def test_not_a_project_and_missing_godot(tmp_path):
    with pytest.raises(game.GameError):
        game.GameSession(str(tmp_path), godot="/bin/true", work_root=str(tmp_path / "w")).start()
    with pytest.raises(game.GameError):
        game.GameSession(str(tmp_path), godot="/nonexistent/godot")


def test_bridge_that_never_comes_up_is_an_environment_error(project, tmp_path, monkeypatch):
    monkeypatch.setattr(game, "godot_busy", lambda: "")
    sh = tmp_path / "badgodot"
    sh.write_text("#!/usr/bin/env bash\necho 'AGENT_BRIDGE_LISTEN_FAILED port=1 err=20'\nexit 3\n")
    sh.chmod(0o755)
    with pytest.raises(game.GameError) as e:
        game.GameSession(str(project), godot=str(sh), work_root=str(tmp_path / "w"), startup_timeout=5).start()
    assert "did not come up" in str(e.value)


def test_cli_snapshot_end_to_end_with_fake_godot(project, fake_godot, monkeypatch, tmp_path, capsys):
    from llmplay.cli import main
    sh, _ = fake_godot
    monkeypatch.setattr(game, "godot_busy", lambda: "")
    rc = main(["run", "--provider", "mock", "--snapshot", "--project", str(project), "--godot", str(sh), "--goal", "first_day", "--out-dir", str(tmp_path / "o"), "-q"])
    assert rc == 0, capsys.readouterr()
    assert "snapshot of" in (tmp_path / "o" / "report.md").read_text()
    monkeypatch.setattr(game, "godot_busy", lambda: "99 godot")
    assert main(["run", "--provider", "mock", "--snapshot", "--project", str(project), "--godot", str(sh), "--out-dir", str(tmp_path / "o2"), "-q"]) == 3


def test_relative_out_dir_and_free_port_for_snapshot(project, fake_godot, monkeypatch, tmp_path):
    """Godot runs with another cwd, so every path handed to it must be absolute; the snapshot must not squat on the live 8765."""
    from llmplay.cli import main
    sh, log = fake_godot
    monkeypatch.setattr(game, "godot_busy", lambda: "")
    monkeypatch.chdir(tmp_path)
    assert main(["run", "--provider", "mock", "--snapshot", "--project", str(project), "--godot", str(sh), "--out-dir", "rel_out", "-q"]) == 0
    calls = log.read_text()
    assert "--agent-log " + str(tmp_path / "rel_out") in calls and "--port 8765" not in calls
