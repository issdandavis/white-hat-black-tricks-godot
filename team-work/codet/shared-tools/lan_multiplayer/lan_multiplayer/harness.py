"""Headless 3-peer LAN test harness (host + 2 clients) for the game's whbt-lan/1.

  python3 -m lan_multiplayer.harness --mock-lan                    # offline, seconds, always available
  python3 -m lan_multiplayer.harness --godot-snapshot [--project D] # real Godot on a snapshot copy of godot_slice

Checks (spec.md §6), all through the live whbt-lan/1 bridge contract (lan_status {records}, obs.lan, low, build_*):
  1 ports      host + 2 clients register on unique 127.0.0.1 ports, zero collisions in the whole registry
  2 peers      every peer's lan_status lists the other two by name (peer_count 3)
  3 movement   A moves (`low`) -> host and B see A's new pos within 0.25 m
  4 build      A and B place -> all 3 hold identical records (id, piece, pos, rot_y, by = agent:<bot>); B removes A's
               piece and undoes it; A removes + undoes (restore), places + undoes (remove); per-peer undo, in sync
  5 export     host build_save (player_build/live/1) -> wb import-live (0 errors, all placed, re-import 0 new) ->
               wb validate 0 errors -> wb export chunks; authors survive as by:agent-<bot> tags
Exit: 0 all pass · 1 a check failed · 2 bad input · 3 environment (Godot missing/busy, LAN flags not wired yet).
Prints `LAN_HARNESS_DONE pass=<n>/5` last. Reports: <out>/report.json + report.md.
MIT License - original code for White Hat, Black Tricks.
"""
import argparse
import json
import math
import os
import secrets
import sys
import time

from . import proto as P
from .client import BridgeClient, BridgeError
from .export import ExportError
from .launcher import (LIVE_PROJECT, SNAPSHOT_DEFAULT, LanBotsError, Session, find_godot, lan_flags_wired,
                       make_snapshot, other_godots, same_path)
from .registry import Registry, RegistryError

TOL = 0.25
SETTLE_S = 3.0


class Check:
    def __init__(self, n, name):
        self.n, self.name, self.ok, self.notes, self.t0, self.t1 = n, name, False, [], None, None

    def start(self):
        self.t0 = time.time()
        return self

    def note(self, s):
        self.notes.append(s)

    def as_dict(self):
        return {"n": self.n, "name": self.name, "ok": self.ok, "notes": self.notes,
                "secs": round(self.t1 - self.t0, 3) if self.t0 and self.t1 else None}


def poll(fn, timeout=SETTLE_S, step=0.05):
    deadline = time.time() + timeout
    last = None
    while True:
        last = fn()
        if last[0] or time.time() >= deadline:
            return last
        time.sleep(step)


# ---------------------------------------------------------------------------------------------------- protocol views
# The live contract is the game's whbt-lan/1 (godot_slice/docs/lan_multiplayer_status.md): lan_status peers carry
# name/me, build.records holds the replicated piece records, `low` moves, the host writes build_save. The mock
# implements the same shapes, so the same five checks run on the mock and on real Godot.
class View:
    def __init__(self, c):
        self.c = c
        self.no_wait = False

    def lan(self):
        r = self.c.ok("lan_status", records=True)["result"]
        me = r.get("bot_name")
        others = {}
        for p in r.get("peers", []):
            name = p.get("bot_name") or p.get("name")
            if p.get("me") or ("me" in p and name == me):
                continue
            others[name] = p
        return me, others, r

    def settle(self, ms=50):
        time.sleep(ms / 1000.0)

    def records(self):
        recs = (self.lan()[2].get("build") or {}).get("records") or []
        return {x["id"]: {"piece": x["piece"], "pos": [round(float(v), 2) for v in x["pos"]],
                          "rot_y": round(float(x["rot_y"]), 1), "by": x.get("by", ""),
                          "author": str(x.get("by", "")).split(":", 1)[-1]} for x in recs}


def rec_digest(recs):
    import hashlib
    return hashlib.sha256(json.dumps(sorted(recs.items()), sort_keys=True).encode()).hexdigest()[:16]


def run(backend="mock", project=None, bots=("codet", "peyton"), host="host", session=None, registry=None,
        out_dir=None, timeout=None, state_dir=None):
    sid = session or f"smoke-{secrets.token_hex(2)}"
    out_dir = os.path.abspath(out_dir or os.path.join("/tmp/hbt-lan", sid, "harness"))
    os.makedirs(out_dir, exist_ok=True)
    reg = registry or Registry()
    ses = Session(sid, reg, state_dir or "/tmp/hbt-lan")
    a_name, b_name = bots
    checks = [Check(1, "ports"), Check(2, "peers"), Check(3, "movement"), Check(4, "build"), Check(5, "export")]
    rep = {"session": sid, "backend": backend, "project": project, "bots": [host, a_name, b_name], "checks": []}
    clients = {}
    settle = SETTLE_S if backend == "mock" else 30.0
    call_timeout = 15 if backend == "mock" else 120
    try:
        started = ses.up([a_name, b_name], backend, project, host_name=host, timeout=timeout)
        rep["started"] = [{k: e.get(k) for k in ("bot", "role", "lan_port", "agent_port", "pid")} for e in started]
        # ---------------------------------------------------------------- 1 ports
        c1 = checks[0].start()
        mine = reg.entries(sid)
        everyone = reg.entries()
        lan = [e["lan_port"] for e in everyone if e.get("lan_port")]
        agent = [e["agent_port"] for e in everyone if e.get("agent_port")]
        c1.note(f"session entries {len(mine)}: " + ", ".join(f"{e['bot']}={e['role']}@{e.get('lan_port') or ''}"
                                                              f"/{e['agent_port']}" for e in mine))
        c1.note(f"registry-wide: {len(agent)} bridge ports, {len(lan)} ENet ports, all on 127.0.0.1")
        for e in mine:
            clients[e["bot"]] = BridgeClient(e["agent_port"], timeout=call_timeout).connect(wait=5)
        hellos = {b: c.hello()["result"] for b, c in clients.items()}
        c1.ok = (len(mine) == 3 and len(set(agent)) == len(agent) and len(set(lan)) == len(lan)
                 and all(e["host"] == "127.0.0.1" for e in mine) and all(e.get("pid") for e in mine)
                 and len({e["agent_port"] for e in mine}) == 3 and len(hellos) == 3)
        V = {b: View(c) for b, c in clients.items()}
        H, A, B = V[host], V[a_name], V[b_name]
        # ---------------------------------------------------------------- 2 peers
        c2 = checks[1].start()
        names = {host, a_name, b_name}
        protocol = {}

        def peers_ok():
            seen = {}
            okk = True
            for b, v in V.items():
                me, others, r = v.lan()
                protocol[b] = r.get("protocol", "?")
                seen[b] = sorted(others)
                okk = okk and me == b and set(others) == names - {b}
            return okk, seen
        ok2, seen = poll(peers_ok, settle, 0.25 if backend != "mock" else 0.05)
        rep["protocol"] = sorted(set(protocol.values()))
        c2.note(f"lan_status peers by bot: {seen}; protocol {rep['protocol']}")
        c2.ok = ok2
        # ---------------------------------------------------------------- 3 movement
        c3 = checks[2].start()
        t0 = time.time()
        r = A.c.ok("low", move=[0.0, -1.0], look=[0.9, 0.0], frames=90)
        how = "low move=[0,-1] look=[0.9,0] frames=90"
        target = [float(v) for v in r["obs"]["jules"]["pos"]]

        def a_seen():
            got = {}
            for b in (host, b_name):
                V[b].settle()
                p = V[b].lan()[1].get(a_name) or {}
                got[b] = p.get("pos")
            return all(g and math.dist(g, target) <= TOL for g in got.values()), got
        ok3, got = poll(a_seen, settle)
        c3.note(f"{a_name} moved ({how}) to {target}; seen as {got} after {time.time() - t0:.2f}s (tol {TOL} m)")
        c3.ok = ok3
        # ---------------------------------------------------------------- 4 build
        c4 = checks[3].start()
        for v in (A, B):
            v.c.ok("build_mode", on=True)
        base = target
        ra = A.c.ok("build_place", piece="wall", pos=[base[0] + 7.0, base[1], base[2]], rot=0)["result"]
        rb = B.c.ok("build_place", piece="floor", pos=[base[0] - 9.0, base[1], base[2] + 9.0], rot=90)["result"]
        ida, idb = ra["id"], rb["id"]
        c4.note(f"{a_name} placed wall {ida} ({(ra.get('lan') or {}).get('authority', 'host')} authority); "
                f"{b_name} placed floor {idb}")

        def in_sync(want, gone=()):
            def f():
                views = {b: v.records() for b, v in V.items()}
                digests = {b: rec_digest(x) for b, x in views.items()}
                okk = len(set(digests.values())) == 1
                ref = views[host]
                for pid, author in want.items():
                    okk = okk and pid in ref and ref[pid]["author"] == author
                okk = okk and not any(g in ref for g in gone)
                return okk, (digests, ref)
            return poll(f, settle, 0.05 if backend == "mock" else 0.25)
        ok_a, (dg, ref) = in_sync({ida: a_name, idb: b_name})
        c4.note(f"both pieces on all 3 peers with identical records (id/piece/pos/rot/by): {ok_a} "
                f"(records digest {sorted(set(dg.values()))})")
        if ok_a:
            c4.note("records: " + "; ".join(f"{k} {v['piece']} at {v['pos']} rot {v['rot_y']} by {v['by']}"
                                            for k, v in sorted(ref.items())))
        rej = B.c.call("build_remove", id=ida)
        cross = bool(rej.get("ok"))
        ok_gone_b, _ = in_sync({idb: b_name}, gone=[ida]) if cross else (False, None)
        ub = B.c.call("build_undo")
        c4.note(f"{b_name} removes {a_name}'s {ida} (any peer may remove in whbt-lan/1): {cross}, gone everywhere "
                f"{ok_gone_b}; {b_name} undo -> {(ub.get('result') or {}).get('undid')}")
        not_owner = cross and ok_gone_b and (ub.get("result") or {}).get("undid") == "remove"
        ok_back, _ = in_sync({ida: a_name, idb: b_name})
        A.c.ok("build_remove", id=ida)
        ok_rm, _ = in_sync({idb: b_name}, gone=[ida])
        un = A.c.ok("build_undo")["result"]
        ok_un, _ = in_sync({ida: a_name, idb: b_name})
        c4.note(f"{a_name} removed {ida}: gone everywhere {ok_rm}; undo ({un.get('undid')}) restored it everywhere {ok_un}")
        r2 = A.c.ok("build_place", piece="ramp", pos=[base[0] + 7.0, base[1], base[2] - 9.0], rot=180)["result"]
        ok_r2, _ = in_sync({ida: a_name, idb: b_name, r2["id"]: a_name})
        un2 = A.c.ok("build_undo")["result"]
        ok_un2, (dg2, ref2) = in_sync({ida: a_name, idb: b_name}, gone=[r2["id"]])
        c4.note(f"{a_name} placed ramp {r2['id']} ({ok_r2}) then undo ({un2.get('undid')}) removed it everywhere {ok_un2}")
        final = {b: sorted(v.records()) for b, v in V.items()}
        c4.note(f"final pieces per peer: {final}; records digest {sorted(set(dg2.values()))}")
        c4.ok = (ok_a and not_owner and ok_back and ok_rm and ok_un and ok_r2 and ok_un2 and len(set(dg2.values())) == 1
                 and all(x == sorted([ida, idb]) for x in final.values()))
        # ---------------------------------------------------------------- 5 export
        for c in clients.values():
            c.close()
        clients = {}
        c5 = checks[4].start()
        try:
            ex = ses.export_world(os.path.join(out_dir, "export"))
            c5.ok = bool(ex["ok"]) and {a_name, b_name} <= set(ex.get("authors", []))
        except ExportError as e:
            ex = dict(e.report, error=str(e))
        st = ex.get("steps", {})
        c5.note(f"shared build {ex.get('session_file')} ({ex.get('source')}) -> {ex.get('live')}; authors {ex.get('authors')}")
        c5.note(f"wb import-live: placed {st.get('import_live', {}).get('placed')}, skipped "
                f"{st.get('import_live', {}).get('skipped')}; re-import dry-run to_place "
                f"{st.get('reimport_dry_run', {}).get('to_place')} to_remove {st.get('reimport_dry_run', {}).get('to_remove')}")
        c5.note(f"wb validate: {st.get('validate', {}).get('errors')} errors, {st.get('validate', {}).get('warnings')} "
                f"warnings; wb export chunks {st.get('export', {}).get('chunks')}")
        c5.note(f"readback: {ex.get('readback', {}).get('entities')} entities, by-tags "
                f"{ex.get('readback', {}).get('authors')}, "
                f"mismatches {ex.get('readback', {}).get('mismatches')}")
        if ex.get("error"):
            c5.note(f"error: {ex['error']}")
        rep["export"] = ex
    except (LanBotsError, BridgeError, RegistryError, KeyError, OSError) as e:
        rep["error"] = f"{type(e).__name__}: {e}"
        if isinstance(e, LanBotsError) and e.code == 3:
            rep["exit"] = 3
    finally:
        for c in clients.values():
            c.close()
        try:
            rep["down"] = ses.down()
        except Exception as e:  # noqa: BLE001 - never leave processes behind silently
            rep["down_error"] = str(e)
    t_end = time.time()
    for i, c in enumerate(checks):
        nxt = checks[i + 1].t0 if i + 1 < len(checks) else None
        c.t1 = c.t1 or nxt or t_end
    rep["checks"] = [c.as_dict() for c in checks]
    rep["passed"] = sum(1 for c in checks if c.ok)
    rep.setdefault("exit", 0 if rep["passed"] == 5 else 1)
    P.save_json(os.path.join(out_dir, "report.json"), rep)
    with open(os.path.join(out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write(render_md(rep))
    rep["out_dir"] = out_dir
    return rep


def render_md(rep):
    L = [f"# LAN harness — session `{rep['session']}` ({rep['backend']})", "",
         f"Peers: {', '.join(rep['bots'])} · passed **{rep['passed']}/5** · exit {rep['exit']}", ""]
    if rep.get("error"):
        L += [f"**Error:** {rep['error']}", ""]
    for c in rep["checks"]:
        L.append(f"## {c['n']}. {c['name']} — {'PASS' if c['ok'] else 'FAIL'} ({c['secs']} s)")
        L += [f"- {n}" for n in c["notes"]] + [""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lan-harness", description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--mock-lan", action="store_true", help="pure-Python mock (default)")
    g.add_argument("--godot-snapshot", action="store_true", help="real Godot on a snapshot of godot_slice")
    ap.add_argument("--project", help=f"snapshot project for --godot-snapshot (default {SNAPSHOT_DEFAULT})")
    ap.add_argument("--make-snapshot", action="store_true", help="copy godot_slice to the snapshot path if missing")
    ap.add_argument("--allow-busy", action="store_true")
    ap.add_argument("--bots", default="codet,peyton", help="exactly two client bot slugs (A,B)")
    ap.add_argument("--host-name", default="host")
    ap.add_argument("--session")
    ap.add_argument("--registry")
    ap.add_argument("--out")
    ap.add_argument("--timeout", type=float)
    ap.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        bots = [P.check_bot(b.strip()) for b in a.bots.split(",") if b.strip()]
        if len(bots) != 2 or len({*bots, a.host_name}) != 3:
            raise ValueError("--bots needs exactly two distinct slugs, different from --host-name")
        P.check_bot(a.host_name)
        if a.session:
            P.check_session(a.session)
    except ValueError as e:
        print(f"lan-harness: {e}", file=sys.stderr)
        print("LAN_HARNESS_DONE pass=0/5")
        return 2
    backend, project = "mock", None
    if a.godot_snapshot:
        backend = "godot"
        project = os.path.abspath(a.project or SNAPSHOT_DEFAULT)
        if same_path(project, LIVE_PROJECT):
            print("lan-harness: refusing to run against the live godot_slice; use a snapshot", file=sys.stderr)
            print("LAN_HARNESS_DONE pass=0/5")
            return 2
        src = project if os.path.isfile(os.path.join(project, "project.godot")) else LIVE_PROJECT
        why = None
        if not find_godot():
            why = "Godot binary not found (set $GODOT)"
        elif not lan_flags_wired(src):
            why = (f"LAN flags (--lan-host …, spec.md) are not wired in {src} yet — Gamer Grok's side is pending; "
                   "the --mock-lan run covers the protocol meanwhile")
        elif not a.allow_busy and other_godots():
            why = f"Godot is busy ({len(other_godots())} process(es) running); retry later or pass --allow-busy"
        elif not os.path.isfile(os.path.join(project, "project.godot")):
            if not a.make_snapshot:
                why = f"no snapshot at {project}; pass --make-snapshot to copy godot_slice there"
            else:
                make_snapshot(project)
        if why:
            print(f"lan-harness: {why}", file=sys.stderr)
            print("LAN_HARNESS_DONE pass=0/5 (environment)")
            return 3
    reg = Registry(a.registry) if a.registry else Registry()
    rep = run(backend, project, tuple(bots), a.host_name, a.session, reg, a.out, a.timeout)
    if a.json:
        print(json.dumps(rep, indent=1, default=str))
    else:
        print(render_md(rep))
        print(f"reports: {rep['out_dir']}/report.md + report.json")
    print(f"LAN_HARNESS_DONE pass={rep['passed']}/5")
    return rep["exit"]


if __name__ == "__main__":
    sys.exit(main())
