import json
import os
import subprocess
import sys

import pytest

from fake_api import FakeServer

SERVER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server.py")


class Proc:
    def __init__(self, session, extra=()):
        env = dict(os.environ, INGAME_IDE_SESSION=session, INGAME_IDE_CLIENT="test-agent")
        self.p = subprocess.Popen([sys.executable, SERVER, "--builtin", *extra], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True, env=env)
        self.n = 0

    def send(self, obj):
        self.p.stdin.write((obj if isinstance(obj, str) else json.dumps(obj)) + "\n")
        self.p.stdin.flush()

    def rpc(self, method, params=None):
        self.n += 1
        self.send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}})
        return json.loads(self.p.stdout.readline())

    def close(self):
        self.p.stdin.close()
        out, err = self.p.stdout.read(), self.p.stderr.read()
        rc = self.p.wait(timeout=10)
        return rc, out, err


@pytest.fixture
def fake(tmp_path):
    with FakeServer(tmp_path) as f:
        yield f


def test_handshake_and_tools(fake):
    s = Proc(fake.session)
    r = s.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
    assert r["result"]["protocolVersion"] == "2025-06-18"
    assert r["result"]["serverInfo"]["name"] == "ingame-ide"
    assert "tools" in r["result"]["capabilities"]
    s.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    assert s.rpc("ping")["result"] == {}
    tools = s.rpc("tools/list")["result"]["tools"]
    assert len(tools) == 38
    r = s.rpc("tools/call", {"name": "ide_write_file", "arguments": {"path": "/home/jules/m.harbor", "text": "print(3)"}})
    assert r["result"]["isError"] is False
    assert r["result"]["structuredContent"]["ok"] is True
    assert json.loads(r["result"]["content"][0]["text"])["path"] == "/home/jules/m.harbor"
    r = s.rpc("tools/call", {"name": "ide_read_file", "arguments": {"path": "/home/jules/m.harbor"}})
    assert r["result"]["structuredContent"]["text"] == "print(3)"
    r = s.rpc("tools/call", {"name": "ide_read_file", "arguments": {"path": "/nope"}})
    assert r["result"]["isError"] is True
    rc, out, err = s.close()
    assert rc == 0
    assert fake.token not in out and fake.token not in err
    assert fake.ide.calls[-1][2] == "test-agent"


def test_unknown_version_gets_latest(fake):
    s = Proc(fake.session)
    r = s.rpc("initialize", {"protocolVersion": "1999-01-01", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
    assert r["result"]["protocolVersion"] == "2025-06-18"
    s.close()


def test_protocol_errors(fake):
    s = Proc(fake.session)
    assert s.rpc("nope/method")["error"]["code"] == -32601
    assert s.rpc("tools/call", {"name": "ide_missing", "arguments": {}})["error"]["code"] == -32602
    assert s.rpc("tools/call", {"name": "ide_get_state", "arguments": []})["error"]["code"] == -32602
    s.send("{not json")
    assert json.loads(s.p.stdout.readline())["error"]["code"] == -32700
    s.send({"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {}})   # notification: no reply
    assert s.rpc("ping")["id"] == s.n
    s.close()


def test_game_not_running_is_a_tool_error(tmp_path):
    s = Proc(str(tmp_path / "missing.json"))
    s.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
    r = s.rpc("tools/call", {"name": "ide_get_state", "arguments": {}})
    assert r["result"]["isError"] is True
    assert r["result"]["structuredContent"]["error"] == "unreachable"
    s.close()
