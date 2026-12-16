"""Port registry: fcntl locking, collision-free allocation, stale-PID reaping, atomic writes."""
import json
import multiprocessing
import os
import socket
import subprocess
import sys
import time

import pytest

from lan_multiplayer.registry import Registry, RegistryError, pid_alive, port_free
from conftest import TEST_AGENT, TEST_LAN


def test_allocate_host_and_peers_unique(reg):
    h = reg.allocate("host", "host", "s1")
    a = reg.allocate("codet", "headless-peer", "s1", zone="r0_0")
    b = reg.allocate("peyton", "rendered-client", "s1")
    assert h["lan_port"] >= TEST_LAN[0] and h["agent_port"] >= TEST_AGENT[0]
    assert a["lan_port"] is None and b["lan_port"] is None
    ports = [h["agent_port"], a["agent_port"], b["agent_port"]]
    assert len(set(ports)) == 3 and all(e["host"] == "127.0.0.1" for e in (h, a, b))
    assert a["zone"] == "r0_0" and a["marker"] == "--bot-name=codet"
    # second session gets different ports too
    h2 = reg.allocate("host", "host", "s2")
    assert h2["lan_port"] != h["lan_port"] and h2["agent_port"] not in ports


def test_bad_input_and_duplicates(reg):
    reg.allocate("host", "host", "s1")
    with pytest.raises(RegistryError):
        reg.allocate("host", "headless-peer", "s1")          # same bot twice
    with pytest.raises(RegistryError):
        reg.allocate("other", "host", "s1")                  # two hosts
    with pytest.raises(RegistryError):
        reg.allocate("x", "wizard", "s1")
    with pytest.raises(ValueError):
        reg.allocate("Bad Name", "headless-peer", "s1")
    with pytest.raises(ValueError):
        reg.allocate("ok", "headless-peer", "s1", zone="nope")


def test_server_bot_attaches_to_host(reg):
    with pytest.raises(RegistryError):
        reg.allocate("v", "server-bot", "s1")                # no host yet
    h = reg.allocate("host", "host", "s1")
    v = reg.allocate("v", "server-bot", "s1")
    assert v["agent_port"] is None and v["lan_port"] is None and v["attached_to"] == h["agent_port"]


def test_busy_port_is_skipped_and_explicit_busy_port_is_env_error(reg):
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(1)
    busy = s.getsockname()[1]
    try:
        r = Registry(reg.path, lan_range=TEST_LAN, agent_range=(busy, busy + 3))
        e = r.allocate("codet", "headless-peer", "s1")
        assert e["agent_port"] != busy
        with pytest.raises(RegistryError) as ex:
            r.allocate("peyton", "headless-peer", "s1", agent_port=busy)
        assert ex.value.env
    finally:
        s.close()
    assert port_free(busy)


def test_exhausted_range_is_env_error(reg):
    r = Registry(reg.path, lan_range=TEST_LAN, agent_range=(TEST_AGENT[0], TEST_AGENT[0] + 1))
    r.allocate("a", "headless-peer", "s1")
    r.allocate("b", "headless-peer", "s1")
    with pytest.raises(RegistryError) as ex:
        r.allocate("c", "headless-peer", "s1")
    assert ex.value.env


def test_stale_pid_is_reaped(reg):
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)", "--bot-name=codet"])
    try:
        e = reg.allocate("codet", "headless-peer", "s1")
        reg.set_pid("s1", "codet", p.pid, pgid=p.pid)
        assert [x["bot"] for x in reg.entries()] == ["codet"]
    finally:
        p.kill()
        p.wait()
    assert not pid_alive(p.pid)
    assert reg.entries() == []
    d = json.load(open(reg.path))
    assert d["reaped"][-1]["bot"] == "codet"
    # its port is free for the next bot
    assert reg.allocate("peyton", "headless-peer", "s1")["agent_port"] == e["agent_port"]


def test_pid_reuse_guard_marker(reg):
    reg.allocate("codet", "headless-peer", "s1")
    # our own (alive) pid does not carry --bot-name=codet: treated as stale (pid reused by something else)
    reg.set_pid("s1", "codet", os.getpid())
    assert reg.entries() == []


def test_reservation_without_pid_expires(tmp_path):
    t = [1000.0]
    r = Registry(str(tmp_path / "r.json"), lan_range=TEST_LAN, agent_range=TEST_AGENT, reserve_ttl=10,
                 clock=lambda: t[0])
    r.allocate("codet", "headless-peer", "s1")
    t[0] += 5
    assert len(r.entries()) == 1
    t[0] += 6
    assert r.entries() == [] and r.sessions() == {}


def test_release_and_session_info(reg):
    reg.allocate("host", "host", "s1")
    reg.allocate("codet", "headless-peer", "s1")
    reg.update_session("s1", backend="mock", host_lan_port=1)
    assert reg.session_info("s1")["backend"] == "mock"
    assert [e["bot"] for e in reg.release("s1", "codet")] == ["codet"]
    assert [e["bot"] for e in reg.entries("s1")] == ["host"]
    reg.release("s1")
    assert reg.entries() == [] and reg.session_info("s1") == {}


def test_corrupt_registry_recovers_and_writes_atomically(reg):
    os.makedirs(os.path.dirname(reg.path), exist_ok=True)
    with open(reg.path, "w") as f:
        f.write("{not json")
    reg.allocate("codet", "headless-peer", "s1")
    d = json.load(open(reg.path))
    assert d["schema"] == "hbt-lan/registry/1" and len(d["entries"]) == 1
    leftovers = [f for f in os.listdir(os.path.dirname(reg.path)) if ".tmp-" in f]
    assert leftovers == []


def _alloc_worker(path, i, q):
    r = Registry(path, lan_range=TEST_LAN, agent_range=TEST_AGENT, reserve_ttl=600)
    e = r.allocate(f"bot-{i}", "headless-peer", "conc")
    q.put(e["agent_port"])


def test_concurrent_allocation_from_many_processes(reg):
    q = multiprocessing.get_context("fork").Queue()
    ps = [multiprocessing.get_context("fork").Process(target=_alloc_worker, args=(reg.path, i, q)) for i in range(12)]
    for p in ps:
        p.start()
    for p in ps:
        p.join(30)
        assert p.exitcode == 0
    ports = [q.get(timeout=5) for _ in ps]
    assert len(set(ports)) == 12
    r = Registry(reg.path, lan_range=TEST_LAN, agent_range=TEST_AGENT, reserve_ttl=600)
    assert sorted(e["agent_port"] for e in r.entries("conc")) == sorted(ports)
