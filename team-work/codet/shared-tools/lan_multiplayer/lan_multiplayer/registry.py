"""File-locked port registry for LAN sessions on one box (127.0.0.1 only).

JSON at $HBT_LAN_REGISTRY or /tmp/hbt-lan/registry.json, guarded by an fcntl lock on `<path>.lock` and written
atomically (tmp + rename), so several launchers / bots can allocate at the same time without collisions.

  ENet host ports      7777..7876   (role host)
  AgentBridge ports    8765..8964   (every process that runs a bridge; server-bot virtual peers share the host's)

Entries whose PID is gone (or a zombie, or whose /proc cmdline no longer carries the entry's marker) are reaped
on every locked operation; reservations that never got a PID are reaped after `reserve_ttl` seconds.
MIT License - original code for White Hat, Black Tricks.
"""
import contextlib
import fcntl
import json
import os
import socket
import time

from .proto import check_bot, check_session, check_zone

SCHEMA = "hbt-lan/registry/1"
DEFAULT_PATH = "/tmp/hbt-lan/registry.json"
LAN_RANGE = (7777, 7876)
AGENT_RANGE = (8765, 8964)
ROLES = ("host", "headless-peer", "rendered-client", "server-bot")
RESERVE_TTL = 120.0


class RegistryError(Exception):
    """exit 2 (bad input) unless `env` is True (exit 3: ports exhausted etc.)."""

    def __init__(self, msg, env=False):
        super().__init__(msg)
        self.env = env


def default_path():
    return os.environ.get("HBT_LAN_REGISTRY") or DEFAULT_PATH


def pid_alive(pid):
    if not pid:
        return False
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        with open(f"/proc/{int(pid)}/stat") as f:
            st = f.read().rsplit(")", 1)[1].split()
        if st and st[0] in ("Z", "X"):
            return False
    except OSError:
        pass
    return True


def pid_cmdline(pid):
    try:
        with open(f"/proc/{int(pid)}/cmdline", "rb") as f:
            return f.read().replace(b"\0", b" ").decode("utf-8", "replace")
    except OSError:
        return ""


def port_free(port, host="127.0.0.1"):
    """True if we can bind host:port right now (TCP; ENet uses UDP, so check that too)."""
    for kind in (socket.SOCK_STREAM, socket.SOCK_DGRAM):
        s = socket.socket(socket.AF_INET, kind)
        try:
            if kind == socket.SOCK_STREAM:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((host, port))
        except OSError:
            return False
        finally:
            s.close()
    return True


class Registry:
    def __init__(self, path=None, lan_range=LAN_RANGE, agent_range=AGENT_RANGE, reserve_ttl=RESERVE_TTL,
                 port_check=port_free, clock=time.time):
        self.path = os.path.abspath(path or default_path())
        self.lock_path = self.path + ".lock"
        self.lan_range = lan_range
        self.agent_range = agent_range
        self.reserve_ttl = reserve_ttl
        self.port_check = port_check
        self.clock = clock

    # ------------------------------------------------------------------ storage
    @contextlib.contextmanager
    def locked(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            data = self._read()
            before = json.dumps(data, sort_keys=True)
            self._reap(data)
            yield data
            if json.dumps(data, sort_keys=True) != before:
                self._write(data)
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

    def _read(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                d = json.load(f)
            if d.get("schema") == SCHEMA and isinstance(d.get("entries"), list):
                d.setdefault("sessions", {})
                return d
        except (OSError, ValueError):
            pass
        return {"schema": SCHEMA, "entries": [], "sessions": {}}

    def _write(self, data):
        tmp = f"{self.path}.tmp-{os.getpid()}"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.path)

    # ------------------------------------------------------------------ liveness
    def entry_alive(self, e):
        if e.get("pid"):
            if not pid_alive(e["pid"]):
                return False
            marker = e.get("marker")
            return not marker or marker in pid_cmdline(e["pid"])
        return self.clock() - float(e.get("reserved", 0)) < self.reserve_ttl

    def _reap(self, data):
        keep, gone = [], []
        for e in data["entries"]:
            (keep if self.entry_alive(e) else gone).append(e)
        if gone:
            data["entries"] = keep
            data.setdefault("reaped", [])
            data["reaped"] = (data["reaped"] + [{"bot": e["bot"], "session": e["session"], "pid": e.get("pid"),
                                                 "at": round(self.clock(), 3)} for e in gone])[-50:]
        live_sessions = {e["session"] for e in keep}
        for sid in list(data["sessions"]):
            if sid not in live_sessions and data["sessions"][sid].get("reserved", 0) < self.clock() - self.reserve_ttl:
                del data["sessions"][sid]
        return gone

    def reap(self):
        with self.locked() as d:
            pass
        return d

    # ------------------------------------------------------------------ allocation
    def _pick(self, used, rng, want=None):
        if want is not None:
            want = int(want)
            if want in used:
                raise RegistryError(f"port {want} is already registered")
            if not self.port_check(want):
                raise RegistryError(f"port {want} is in use on 127.0.0.1", env=True)
            return want
        for p in range(rng[0], rng[1] + 1):
            if p not in used and self.port_check(p):
                return p
        raise RegistryError(f"no free port in {rng[0]}..{rng[1]}", env=True)

    def allocate(self, bot, role, session, zone="", lan_port=None, agent_port=None, attached_to=None, meta=None):
        """Reserve ports for one bot. Returns the entry. host -> lan_port + agent_port; headless-peer /
        rendered-client -> agent_port; server-bot -> no ports (shares the host's bridge: attached_to = host port)."""
        check_bot(bot)
        check_session(session)
        zone = check_zone(zone)
        if role not in ROLES:
            raise RegistryError(f"role must be one of {', '.join(ROLES)}")
        with self.locked() as d:
            same = [e for e in d["entries"] if e["session"] == session]
            if any(e["bot"] == bot for e in same):
                raise RegistryError(f"bot {bot!r} is already in session {session!r}")
            if role == "host" and any(e["role"] == "host" for e in same):
                raise RegistryError(f"session {session!r} already has a host")
            used_lan = {e["lan_port"] for e in d["entries"] if e.get("lan_port")}
            used_agent = {e["agent_port"] for e in d["entries"] if e.get("agent_port")}
            e = {"bot": bot, "role": role, "session": session, "zone": zone, "host": "127.0.0.1",
                 "lan_port": None, "agent_port": None, "attached_to": attached_to, "pid": None, "pgid": None,
                 "reserved": round(self.clock(), 3), "marker": f"--bot-name={bot}", "meta": dict(meta or {})}
            if role == "host":
                e["lan_port"] = self._pick(used_lan, self.lan_range, lan_port)
            if role != "server-bot":
                e["agent_port"] = self._pick(used_agent, self.agent_range, agent_port)
            elif not attached_to:
                host = next((h for h in same if h["role"] == "host"), None)
                if host is None:
                    raise RegistryError(f"session {session!r} has no host to attach a server-bot to")
                e["attached_to"] = host["agent_port"]
                e["marker"] = host.get("marker")
            d["entries"].append(e)
            d["sessions"].setdefault(session, {"reserved": round(self.clock(), 3)})
            return dict(e)

    def set_pid(self, session, bot, pid, pgid=None, marker=None, **extra):
        with self.locked() as d:
            for e in d["entries"]:
                if e["session"] == session and e["bot"] == bot:
                    e["pid"] = int(pid)
                    e["pgid"] = int(pgid) if pgid else None
                    if marker is not None:
                        e["marker"] = marker
                    e.update(extra)
                    return dict(e)
        raise RegistryError(f"no entry for {bot!r} in session {session!r}")

    def update_session(self, session, **info):
        with self.locked() as d:
            s = d["sessions"].setdefault(session, {"reserved": round(self.clock(), 3)})
            s.update(info)
            return dict(s)

    def session_info(self, session):
        with self.locked() as d:
            return dict(d["sessions"].get(session) or {})

    def release(self, session, bot=None):
        """Drop entries (one bot, or the whole session). Returns the removed entries."""
        with self.locked() as d:
            out = [e for e in d["entries"] if e["session"] == session and (bot is None or e["bot"] == bot)]
            d["entries"] = [e for e in d["entries"] if e not in out]
            if bot is None:
                d["sessions"].pop(session, None)
            return out

    def entries(self, session=None):
        with self.locked() as d:
            return [dict(e) for e in d["entries"] if session is None or e["session"] == session]

    def sessions(self):
        with self.locked() as d:
            return {k: dict(v) for k, v in d["sessions"].items()}
