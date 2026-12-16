"""lan-bots: start / join / inspect / export / stop a multi-bot LAN session on this box.

  lan-bots up --bots codet,peyton,graphy-2 [--rendered 1] [--server-bots melon-diablo] [--mock-lan | --snapshot [DIR] |
               --project DIR | --live] [--zones codet=r0_0,peyton=r1_0] [--session hbt]
  lan-bots status [--session hbt] [--json]
  lan-bots join --bot new-bot-1 [--zone r1_0] [--mode headless-peer|rendered-client|server-bot]
  lan-bots export-world --out DIR [--world DIR]
  lan-bots down [--session hbt | --all]

Backends: `--mock-lan` (default; pure-Python mock_lan, no Godot), `--snapshot` (copy of godot_slice, made once at
/workspace/lan-snapshot/godot_slice), `--project DIR` (any non-live copy), `--live` (the real godot_slice; only when
explicitly asked). Exit codes: 0 ok · 1 failed (a bot never got ready, unhealthy, export mismatch) · 2 bad input ·
3 environment (no free ports, Godot missing/busy, LAN flags not wired in that project yet).
MIT License - original code for White Hat, Black Tricks.
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time

from . import proto as P
from .client import BridgeClient, BridgeError, probe
from .registry import Registry, RegistryError, pid_alive, pid_cmdline

TOOL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HBT_ROOT = os.environ.get("HBT_ROOT", "/workspace/college-hacker-game")
LIVE_PROJECT = os.path.join(HBT_ROOT, "godot_slice")
SNAPSHOT_DEFAULT = "/workspace/lan-snapshot/godot_slice"
STATE_DIR = os.environ.get("HBT_LAN_STATE", "/tmp/hbt-lan")
MAX_RENDERED = 2
# readiness lines printed by godot_slice/scripts/lan_multiplayer.gd (and the mock): host / client
LAN_READY_MARKERS = ("LAN_HOST_READY", "LAN_CONNECTED", "LAN_READY")
FAIL_RE = re.compile(r"(LAN_FAILED.*|AGENT_BRIDGE_LISTEN_FAILED.*|LAN_HOST_FAILED.*|LAN_JOIN_FAILED.*|LAN_CONNECT_FAILED.*)")
_PROCS = {}  # pid -> Popen (so a long-lived caller, e.g. the harness, can reap its children)


class LanBotsError(Exception):
    def __init__(self, msg, code=1, detail=None):
        super().__init__(msg)
        self.code = code
        self.detail = detail or {}


# ---------------------------------------------------------------------------------------------------- backends
def find_godot():
    for c in (os.environ.get("GODOT"), "/workspace/gamedev/bin/godot", shutil.which("godot"), shutil.which("godot4")):
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None


def same_path(a, b):
    return os.path.realpath(a) == os.path.realpath(b)


def lan_flags_wired(project):
    """True if the project's GDScript parses --lan-host (Gamer Grok's side of spec.md is in)."""
    for dp, dn, fn in os.walk(project):
        dn[:] = [d for d in dn if not d.startswith(".") and d not in ("addons_disabled",)]
        for f in fn:
            if f.endswith(".gd"):
                try:
                    with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as fh:
                        if "--lan-host" in fh.read():
                            return True
                except OSError:
                    continue
    return False


def other_godots(exclude=()):
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit() or int(d) == os.getpid() or int(d) in exclude:
            continue
        cl = pid_cmdline(d)
        exe = cl.split(" ", 1)[0]
        if os.path.basename(exe).startswith("godot") and pid_alive(int(d)):
            out.append({"pid": int(d), "cmd": cl[:160]})
    return out


def make_snapshot(dst=SNAPSHOT_DEFAULT, src=LIVE_PROJECT, refresh=False):
    """One-time copy of the live project (never modifies the source)."""
    if same_path(dst, src):
        raise LanBotsError("snapshot path must not be the live godot_slice", code=2)
    if os.path.isfile(os.path.join(dst, "project.godot")) and not refresh:
        return dst
    if not os.path.isfile(os.path.join(src, "project.godot")):
        raise LanBotsError(f"no Godot project at {src}", code=3)
    tmp = dst.rstrip("/") + ".partial"
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    subprocess.run(["cp", "-a", src, tmp], check=True)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.replace(tmp, dst)
    return dst


def user_args(bot, mode, agent_port, session, host_lan_port=None, join_port=None, zone="", extra=(), color=None):
    """Game user args, exactly the whbt-lan/1 flags (godot_slice/docs/lan_multiplayer_status.md). `mode`, `session`
    and `zone` are launcher/registry metadata only (the game does not read them)."""
    a = ["--agent-bridge", f"--agent-port={agent_port}", f"--bot-name={bot}"]
    if host_lan_port is not None:
        a.append(f"--lan-host={host_lan_port}")
    else:
        a.append(f"--lan-join=127.0.0.1:{join_port}")
    if color:
        a.append(f"--bot-color={color}")
    return a + list(extra)


def command(backend, project, rendered, uargs, session_dir):
    if backend == "mock":
        return [sys.executable, "-m", "lan_multiplayer.mock_lan", "--"] + uargs + [f"--session-dir={session_dir}"]
    godot = find_godot()
    if not godot:
        raise LanBotsError("Godot binary not found (set $GODOT)", code=3)
    cmd = [godot, "--path", project]
    if not rendered:
        cmd += ["--headless", "--fixed-fps", "60"]
        uargs = uargs + ["--agent-fast"]
    elif not os.environ.get("DISPLAY") and shutil.which("xvfb-run"):
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24"] + cmd
    return cmd + ["--"] + uargs


# ---------------------------------------------------------------------------------------------------- session
class Session:
    def __init__(self, session="hbt", registry=None, state_dir=STATE_DIR, out=print):
        self.sid = P.check_session(session)
        self.reg = registry or Registry()
        self.state_dir = os.path.join(state_dir, self.sid)
        self.log_dir = os.path.join(self.state_dir, "logs")
        self.out = out

    def info(self):
        return self.reg.session_info(self.sid)

    # ------------------------------------------------ start one process and wait for it
    def _spawn(self, bot, role, mode, rendered, backend, project, zone, host_lan_port=None, join_port=None,
               timeout=None, attempts=3):
        os.makedirs(self.log_dir, exist_ok=True)
        timeout = timeout or (15.0 if backend == "mock" else 240.0)
        last = None
        for attempt in range(attempts):
            e = self.reg.allocate(bot, role, self.sid, zone=zone,
                                  lan_port=None if role != "host" else (host_lan_port if attempt == 0 else None))
            lport = e["lan_port"] if role == "host" else None
            ua = user_args(bot, mode, e["agent_port"], self.sid, host_lan_port=lport, join_port=join_port, zone=zone)
            cmd = command(backend, project, rendered, ua, self.state_dir)
            log = os.path.join(self.log_dir, f"{bot}.log")
            env = dict(os.environ, PYTHONPATH=TOOL_DIR + (os.pathsep + os.environ["PYTHONPATH"]
                                                          if os.environ.get("PYTHONPATH") else ""))
            with open(log, "ab") as lf:
                lf.write(f"\n== {time.strftime('%Y-%m-%d %H:%M:%S')} lan-bots start: {' '.join(cmd)}\n".encode())
                lf.flush()
                start = os.path.getsize(log)
                proc = subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                        cwd=TOOL_DIR if backend == "mock" else project, env=env,
                                        start_new_session=True)
            _PROCS[proc.pid] = proc
            self.reg.set_pid(self.sid, bot, proc.pid, pgid=proc.pid, log=log, mode=mode, backend=backend,
                             rendered=bool(rendered))
            ok, why = self._wait_ready(proc, log, start, e["agent_port"], timeout, reset=backend == "godot")
            if ok:
                return dict(e, pid=proc.pid, log=log, mode=mode)
            self._kill(proc.pid)
            self.reg.release(self.sid, bot)
            last = why
            if "LISTEN" not in why and "listen" not in why:
                break
        raise LanBotsError(f"{bot} did not become ready: {last}", code=3 if "name_taken" not in str(last) else 1,
                           detail={"bot": bot, "log": os.path.join(self.log_dir, f"{bot}.log")})

    def _wait_ready(self, proc, log, start, port, timeout, reset=False):
        deadline = time.time() + timeout
        bridge = lan = lan_started = False
        while time.time() < deadline:
            with open(log, "rb") as f:
                f.seek(start)
                text = f.read().decode("utf-8", "replace")
            bridge = bridge or "AGENT_BRIDGE_READY" in text
            lan = lan or any(m in text for m in LAN_READY_MARKERS)
            m = FAIL_RE.search(text)
            if m:
                return False, m.group(1).strip()
            rc = proc.poll()
            if rc is not None:
                return False, f"exited with code {rc} before it was ready (log {log})"
            if bridge and (lan or (reset and not lan_started)):
                if reset and not lan_started:
                    # the game starts its LAN session when Main loads (after `reset`); bring the bot into the world
                    try:
                        with BridgeClient(port, timeout=max(30.0, deadline - time.time())).connect() as c:
                            r = c.call("reset", seed=1, start="day1")
                    except (BridgeError, OSError, ValueError) as ex:
                        return False, f"reset failed: {ex}"
                    if not r.get("ok"):
                        return False, f"reset failed: {r.get('error')}"
                    lan_started = True
                    continue
                h = probe(port, timeout=2.0)
                if h and h.get("ok"):
                    return True, ""
            time.sleep(0.1)
        return False, f"not ready after {timeout:.0f}s (bridge={bridge}, lan={lan}; log {log})"

    def _kill(self, pid, grace=5.0):
        try:
            os.killpg(pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            return
        deadline = time.time() + grace
        while time.time() < deadline and pid_alive(pid):
            p = _PROCS.get(pid)
            if p is not None:
                try:
                    p.wait(0.1)
                except subprocess.TimeoutExpired:
                    pass
            else:
                time.sleep(0.1)
        if pid_alive(pid):
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        p = _PROCS.pop(pid, None)
        if p is not None:
            try:
                p.wait(2)
            except subprocess.TimeoutExpired:
                pass

    # ------------------------------------------------ public verbs
    def up(self, bots, backend="mock", project=None, rendered=0, server_bots=(), zones=None, host_name="host",
           rendered_host=False, timeout=None):
        bots = [P.check_bot(b) for b in bots]
        server_bots = [P.check_bot(b) for b in server_bots]
        names = [host_name] + bots + server_bots
        if len(set(names)) != len(names):
            raise LanBotsError(f"bot names must be unique (host is {host_name!r}): {names}", code=2)
        if len(names) > 8:
            raise LanBotsError("at most 8 peers per session (ENet max_clients)", code=2)
        if rendered < 0 or rendered > MAX_RENDERED:
            raise LanBotsError(f"--rendered must be 0..{MAX_RENDERED} on this box (lavapipe CPU)", code=2)
        if rendered_host and server_bots:
            raise LanBotsError("server-bots need a headless server-bot host (drop --rendered-host)", code=2)
        if backend == "godot" and server_bots:
            raise LanBotsError("server-bot virtual peers are a mock-only extension (not in whbt-lan/1 yet); "
                               "use headless peers with Godot", code=2)
        zones = zones or {}
        for z in zones.values():
            P.check_zone(z)
        if self.reg.entries(self.sid):
            raise LanBotsError(f"session {self.sid!r} is already up (lan-bots down --session {self.sid})", code=2)
        if backend == "godot":
            if not os.path.isfile(os.path.join(project or "", "project.godot")):
                raise LanBotsError(f"no Godot project at {project}", code=3)
            if not find_godot():
                raise LanBotsError("Godot binary not found (set $GODOT)", code=3)
            if not lan_flags_wired(project):
                raise LanBotsError(f"LAN flags (--lan-host …, spec.md) are not wired in {project} yet", code=3)
        self.reg.update_session(self.sid, backend=backend, project=project, state_dir=self.state_dir,
                                host=host_name, started=time.strftime("%Y-%m-%dT%H:%M:%S"))
        started = []
        try:
            h = self._spawn(host_name, "host", "full" if rendered_host else "server-bot", rendered_host, backend,
                            project, zones.get(host_name, ""), host_lan_port=None, timeout=timeout)
            started.append(h)
            self.reg.update_session(self.sid, host_lan_port=h["lan_port"], host_agent_port=h["agent_port"])
            for i, b in enumerate(bots):
                rend = i < rendered
                role = "rendered-client" if rend else "headless-peer"
                started.append(self._spawn(b, role, "full" if rend else "headless-peer", rend, backend, project,
                                           zones.get(b, ""), join_port=h["lan_port"], timeout=timeout))
            for b in server_bots:
                started.append(self.spawn_virtual(b, zones.get(b, "")))
        except BaseException:
            self.down()
            raise
        return started

    def spawn_virtual(self, bot, zone=""):
        info = self.info()
        e = self.reg.allocate(bot, "server-bot", self.sid, zone=zone)
        host = next(x for x in self.reg.entries(self.sid) if x["role"] == "host")
        try:
            with BridgeClient(host["agent_port"]).connect() as c:
                r = c.call("peer_spawn", bot_name=bot, zone=zone)
        except BridgeError as ex:
            self.reg.release(self.sid, bot)
            raise LanBotsError(f"peer_spawn {bot}: {ex}", code=1)
        if not r.get("ok"):
            self.reg.release(self.sid, bot)
            raise LanBotsError(f"peer_spawn {bot}: {r.get('error')}", code=1)
        self.reg.set_pid(self.sid, bot, host["pid"], pgid=None, marker=host.get("marker"),
                         peer_id=r["result"]["peer_id"], mode="server-bot", backend=info.get("backend"))
        return dict(e, pid=host["pid"], peer_id=r["result"]["peer_id"], mode="server-bot")

    def join(self, bot, zone="", mode="headless-peer", timeout=None):
        info = self.info()
        if not info.get("host_lan_port"):
            raise LanBotsError(f"session {self.sid!r} is not up (lan-bots up first)", code=1)
        if mode == "server-bot":
            if info.get("backend") == "godot":
                raise LanBotsError("server-bot virtual peers are mock-only (not in whbt-lan/1 yet)", code=2)
            return self.spawn_virtual(P.check_bot(bot), P.check_zone(zone))
        if mode not in ("headless-peer", "rendered-client"):
            raise LanBotsError("--mode must be headless-peer, rendered-client or server-bot", code=2)
        rend = mode == "rendered-client"
        if rend and sum(1 for e in self.reg.entries(self.sid) if e.get("rendered")) >= MAX_RENDERED:
            raise LanBotsError(f"already {MAX_RENDERED} rendered clients on this box", code=3)
        return self._spawn(P.check_bot(bot), mode, "full" if rend else "headless-peer", rend, info["backend"],
                           info.get("project"), P.check_zone(zone), join_port=info["host_lan_port"], timeout=timeout)

    def status(self, do_probe=True):
        es = self.reg.entries(self.sid)
        rows = []
        for e in es:
            port = e.get("agent_port") or e.get("attached_to")
            row = {k: e.get(k) for k in ("bot", "role", "mode", "zone", "lan_port", "agent_port", "attached_to",
                                         "pid", "log", "backend")}
            row["alive"] = pid_alive(e.get("pid"))
            if do_probe and e["role"] != "server-bot" and row["alive"]:
                h = probe(port, timeout=1.0)
                row["bridge"] = "ok" if h and h.get("ok") else ("busy" if h else "no-answer")
                lan = (h or {}).get("obs", {}).get("lan")
                if lan:
                    row["peers_seen"] = max(0, int(lan.get("peer_count", 0)) - 1)
                    row["lan_state"] = lan.get("state")
                    row["build_pieces"] = (lan.get("build") or {}).get("pieces")
            rows.append(row)
        return {"session": self.sid, "info": self.info(), "bots": rows,
                "healthy": bool(rows) and all(r["alive"] and r.get("bridge", "ok") in ("ok", "busy") for r in rows)}

    def export_world(self, out_dir, world_dir=None):
        from .export import export_world
        host = next((e for e in self.reg.entries(self.sid) if e["role"] == "host"), None)
        if host is None:
            raise LanBotsError(f"session {self.sid!r} has no running host", code=1)
        os.makedirs(out_dir, exist_ok=True)
        # whbt-lan/1: build_save is written once, by the host (player_build/live/1, every author's pieces)
        path = os.path.abspath(os.path.join(out_dir, f"live_build_{self.sid}.json"))
        with BridgeClient(host["agent_port"], timeout=120).connect() as c:
            r = c.call("build_save", path=path)
        if not r.get("ok"):
            raise LanBotsError(f"shared build save failed: {r.get('error')}", code=1)
        src = r["result"].get("abs_path") or path
        rep = export_world(src, out_dir, world_dir=world_dir)
        rep["session_file"] = src
        return rep

    def down(self):
        es = self.reg.entries(self.sid)
        stopped = []
        for e in sorted(es, key=lambda x: x["role"] == "host"):  # clients first, host last
            if e["role"] == "server-bot":
                continue
            pid = e.get("pid")
            if pid and pid_alive(pid) and e.get("marker") and e["marker"] in pid_cmdline(pid):
                self._kill(pid)
                stopped.append(e["bot"])
        self.reg.release(self.sid)
        return {"session": self.sid, "stopped": stopped, "released": [e["bot"] for e in es]}


# ---------------------------------------------------------------------------------------------------- CLI
def _zones(s):
    out = {}
    for part in (s or "").split(","):
        if part.strip():
            if "=" not in part:
                raise ValueError(f"--zones wants bot=rX_Y pairs, got {part!r}")
            b, z = part.split("=", 1)
            out[P.check_bot(b.strip())] = P.check_zone(z.strip())
    return out


def build_parser():
    ap = argparse.ArgumentParser(prog="lan-bots", description="Multi-bot LAN sessions for White Hat, Black Tricks.")
    ap.add_argument("--registry", help="registry JSON (default $HBT_LAN_REGISTRY or /tmp/hbt-lan/registry.json)")
    ap.add_argument("--state-dir", default=STATE_DIR, help="logs + session files (default /tmp/hbt-lan)")
    ap.add_argument("--session", default="hbt", help="session id (default hbt)")
    ap.add_argument("--json", action="store_true")
    sp = ap.add_subparsers(dest="cmd", required=True)
    u = sp.add_parser("up", help="start 1 host + N bots")
    u.add_argument("--bots", required=True, help="comma list of bot slugs, e.g. codet,peyton,graphy-2")
    u.add_argument("--server-bots", default="", help="comma list of virtual bots inside the host (server-bot mode)")
    u.add_argument("--host-name", default="host")
    u.add_argument("--rendered", type=int, default=0, help=f"how many bots run a rendered client (0..{MAX_RENDERED})")
    u.add_argument("--rendered-host", action="store_true", help="the host renders too (human at the keyboard)")
    u.add_argument("--zones", default="", help="bot=rX_Y,… build-zone hints")
    g = u.add_mutually_exclusive_group()
    g.add_argument("--mock-lan", action="store_true", help="pure-Python mock (default)")
    g.add_argument("--snapshot", nargs="?", const=SNAPSHOT_DEFAULT, help=f"Godot on a snapshot copy (default {SNAPSHOT_DEFAULT})")
    g.add_argument("--project", help="Godot on this (non-live) project folder")
    g.add_argument("--live", action="store_true", help="Godot on the LIVE godot_slice (explicit opt-in)")
    u.add_argument("--refresh-snapshot", action="store_true")
    u.add_argument("--allow-busy", action="store_true", help="start Godot even if other Godot processes run")
    u.add_argument("--timeout", type=float)
    j = sp.add_parser("join", help="add one bot to a running session")
    j.add_argument("--bot", required=True)
    j.add_argument("--zone", default="")
    j.add_argument("--mode", default="headless-peer", choices=["headless-peer", "rendered-client", "server-bot"])
    j.add_argument("--timeout", type=float)
    s = sp.add_parser("status", help="registry + liveness + bridge probe")
    s.add_argument("--no-probe", action="store_true")
    s.add_argument("--all", action="store_true", help="every session in the registry")
    e = sp.add_parser("export-world", help="save the shared build and round-trip it through wb import-live")
    e.add_argument("--out", required=True)
    e.add_argument("--world", help="import into this existing world_build world (default: a fresh one in --out)")
    d = sp.add_parser("down", help="stop the session's processes and release its ports")
    d.add_argument("--all", action="store_true", help="every session in the registry")
    return ap


def resolve_backend(a):
    if a.live:
        return "godot", LIVE_PROJECT
    if a.project:
        if same_path(a.project, LIVE_PROJECT):
            raise LanBotsError("--project points at the live godot_slice; pass --live to really use it", code=2)
        return "godot", os.path.abspath(a.project)
    if a.snapshot:
        if same_path(a.snapshot, LIVE_PROJECT):
            raise LanBotsError("--snapshot must not be the live godot_slice", code=2)
        return "godot", make_snapshot(a.snapshot, refresh=a.refresh_snapshot)
    return "mock", None


def _print(a, data, text):
    print(json.dumps(data, indent=1) if a.json else text)


def main(argv=None):
    ap = build_parser()
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        reg = Registry(a.registry) if a.registry else Registry()
        if a.cmd in ("status", "down") and a.all:
            sids = sorted({e["session"] for e in reg.entries()} | set(reg.sessions()))
            res = [getattr(Session(s, reg, a.state_dir), a.cmd)() for s in sids]
            _print(a, res, "\n".join(json.dumps(r) for r in res) or "(no sessions)")
            return 0
        ses = Session(a.session, reg, a.state_dir)
        if a.cmd == "up":
            backend, project = resolve_backend(a)
            if backend == "godot" and not a.allow_busy:
                busy = other_godots()
                if busy:
                    raise LanBotsError(f"Godot is busy ({len(busy)} process(es), e.g. pid {busy[0]['pid']}); "
                                       "retry later or pass --allow-busy", code=3)
            started = ses.up([b for b in a.bots.split(",") if b.strip()], backend, project, a.rendered,
                             [b for b in a.server_bots.split(",") if b.strip()], _zones(a.zones), a.host_name,
                             a.rendered_host, a.timeout)
            txt = [f"session {ses.sid} up ({backend}{': ' + project if project else ''})"]
            for e in started:
                txt.append(f"  {e['bot']:14} {e['role']:16} lan={e.get('lan_port') or '-':<6} "
                           f"agent={e.get('agent_port') or ('via ' + str(e.get('attached_to'))):<10} "
                           f"pid={e.get('pid')} zone={e.get('zone') or '-'}")
            _print(a, {"ok": True, "session": ses.sid, "backend": backend, "bots": started}, "\n".join(txt))
        elif a.cmd == "join":
            e = ses.join(a.bot, a.zone, a.mode, a.timeout)
            _print(a, {"ok": True, "bot": e}, f"{e['bot']} joined {ses.sid} as {e['role']} "
                                              f"(agent port {e.get('agent_port') or e.get('attached_to')})")
        elif a.cmd == "status":
            st = ses.status(not a.no_probe)
            lines = [f"session {ses.sid}: {'healthy' if st['healthy'] else 'NOT healthy'} "
                     f"({st['info'].get('backend', '?')})"]
            for r in st["bots"]:
                lines.append(f"  {r['bot']:14} {r['role']:16} alive={r['alive']} bridge={r.get('bridge', '-')} "
                             f"agent={r.get('agent_port') or r.get('attached_to')} lan={r.get('lan_port') or '-'} "
                             f"peers_seen={r.get('peers_seen', '-')}")
            _print(a, st, "\n".join(lines))
            return 0 if st["healthy"] else 1
        elif a.cmd == "export-world":
            from .export import ExportError
            try:
                rep = ses.export_world(a.out, a.world)
            except ExportError as ex:
                _print(a, dict(ex.report, ok=False, error=str(ex)), f"export FAILED: {ex}")
                return ex.code
            _print(a, rep, f"exported {rep['pieces']} pieces by {', '.join(rep['authors'])} -> {rep['world']} "
                           f"(placed {rep['steps']['import_live']['placed']}, validate errors "
                           f"{rep['steps']['validate']['errors']}, chunks {len(rep['steps'].get('export', {}).get('chunks', []))})")
        elif a.cmd == "down":
            r = ses.down()
            _print(a, r, f"session {ses.sid} down: stopped {', '.join(r['stopped']) or 'nothing'}")
        return 0
    except LanBotsError as e:
        print(f"lan-bots: {e}", file=sys.stderr)
        if a.json:
            print(json.dumps({"ok": False, "error": str(e), "detail": e.detail}))
        return e.code
    except RegistryError as e:
        print(f"lan-bots: {e}", file=sys.stderr)
        return 3 if e.env else 2
    except ValueError as e:
        print(f"lan-bots: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
