import pytest
from campusos.vfs import VirtualFS, VfsError, HarborNet, ExternalHostError, normalize_path, HOME


def test_normalize_and_no_escape():
    assert normalize_path("a/../b", "/home/jules") == "/home/jules/b"
    assert normalize_path("../../../../etc/passwd", "/home/jules") == "/etc/passwd"  # clamped to virtual root
    assert normalize_path("//x//y") == "/x/y"
    assert normalize_path("~/labs") == HOME + "/labs"
    for bad in ("", "a\x00b", "a\\b", "x" * 300, None):
        with pytest.raises(VfsError):
            normalize_path(bad)


def test_crud():
    fs = VirtualFS()
    fs.write(HOME + "/a.txt", "hi")
    assert fs.read(HOME + "/a.txt") == "hi"
    assert "a.txt" in fs.listdir(HOME)
    fs.mkdir(HOME + "/d/e")
    assert "d/" in fs.listdir(HOME)
    with pytest.raises(VfsError):
        fs.delete(HOME + "/d")          # not empty
    fs.delete(HOME + "/d", recursive=True)
    fs.delete(HOME + "/a.txt")
    with pytest.raises(VfsError):
        fs.read(HOME + "/a.txt")
    with pytest.raises(VfsError):
        fs.write(HOME + "/nodir/x", "x")


def test_readonly_and_limits():
    fs = VirtualFS()
    for p in ("/etc/motd", HOME + "/grades/x.json", "/usr/x"):
        with pytest.raises(VfsError):
            fs.write(p, "forged")
    with pytest.raises(VfsError):
        fs.delete("/etc/motd")
    with pytest.raises(VfsError):
        fs.write(HOME + "/big", "x" * 70_000)
    fs.write(HOME + "/grades/sys.json", "ok", system=True)


def test_snapshot_round_trip_and_validation():
    fs = VirtualFS()
    fs.write(HOME + "/n.txt", "héllo\nworld")
    fs.mkdir(HOME + "/sub")
    snap = fs.snapshot()
    fs2 = VirtualFS.from_snapshot(snap)
    assert fs2.snapshot() == snap
    import json
    assert VirtualFS.from_snapshot(json.loads(json.dumps(snap))).read(HOME + "/n.txt") == "héllo\nworld"
    bad = [
        {**snap, "schema": "x"},
        {**snap, "files": {"/../evil": "x"}},
        {**snap, "files": {"/nodir/x": "x"}},
        {**snap, "files": {"rel": "x"}},
        {**snap, "files": {HOME + "/n.txt": 5}},
        {**snap, "files": {"/": "x"}},
        "nope",
    ]
    for b in bad:
        with pytest.raises(VfsError):
            VirtualFS.from_snapshot(b)


@pytest.mark.parametrize("name", [
    "lms.harborstate.edu", "UNION.HARBORSTATE.EDU", "lab04.harborstate.edu.", ])
def test_harbornet_accepts_fictional(name):
    assert HarborNet().resolve(name).name.endswith(".harborstate.edu")


@pytest.mark.parametrize("name", [
    "google.com", "8.8.8.8", "127.0.0.1", "localhost", "10.44.1.10", "::1",
    "evil.harborstate.edu", "lms.harborstate.edu.evil.com", "harborstate.edu",
    "lms.harborstate.edu\nevil.com", "", None, 5, "lms.harborstate.edu@evil.com",
    "http://lms.harborstate.edu"])
def test_harbornet_rejects_external(name):
    with pytest.raises(ExternalHostError):
        HarborNet().resolve(name)


def test_ping_deterministic_and_down_host():
    n = HarborNet()
    assert n.ping("lms.harborstate.edu") == n.ping("lms.harborstate.edu")
    assert n.ping("annex.harborstate.edu")["up"] is False


def test_harbornet_never_uses_sockets(monkeypatch):
    import socket
    def boom(*a, **k): raise AssertionError("socket used")
    monkeypatch.setattr(socket, "getaddrinfo", boom)
    monkeypatch.setattr(socket, "socket", boom)
    HarborNet().ping("lab04.harborstate.edu")
    with pytest.raises(ExternalHostError):
        HarborNet().ping("example.com")
