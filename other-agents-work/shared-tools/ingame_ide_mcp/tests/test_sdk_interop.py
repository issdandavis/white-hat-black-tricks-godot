"""Interop with the OFFICIAL mcp client SDK (in .venv). Skipped when the venv / SDK is not installed."""
import json
import os
import subprocess

import pytest

from fake_api import FakeServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VPY = os.path.join(ROOT, ".venv", "bin", "python")
CHECK = os.path.join(ROOT, "tests", "sdk_client_check.py")


def _sdk_ok():
    if not os.path.exists(VPY):
        return False
    return subprocess.run([VPY, "-c", "import mcp.client.stdio, mcp.server.mcpserver"], capture_output=True).returncode == 0


pytestmark = pytest.mark.skipif(not _sdk_ok(), reason="official mcp SDK venv not installed (.venv)")


@pytest.mark.parametrize("mode", ["builtin", "sdk"])
def test_official_client_talks_to_server(tmp_path, mode):
    with FakeServer(tmp_path) as f:
        p = subprocess.run([VPY, CHECK, f.session, mode], capture_output=True, text=True, timeout=90)
        assert p.returncode == 0, p.stderr[-2000:]
        r = json.loads(p.stdout.strip().splitlines()[-1])
        assert r["server"] == "ingame-ide"
        assert len(r["tools"]) == 38
        assert r["write_error"] is False
        assert json.loads(r["read_text"])["text"] == "print(7)"
        assert r["bad_is_error"] is True
        assert f.token not in p.stdout and f.token not in p.stderr
        assert f.ide.calls[-1][2] == "sdk-" + mode
