#!/usr/bin/env python3
"""LAN multiplayer integration check (standard library): 1 headless host + 2 headless clients on 127.0.0.1,
then a late joiner. Everything goes through the AgentBridge, one bridge port per Godot.

    python3 tools/agent_client/lan_multiplayer_check.py [--enet 17777] [--ports 19201,19202,19203,19204]

Checks: all peers connect (names, counts, colours); client A's moves show up on the host and client B; pieces placed
by A and B replicate with identical id / piece / pos / rot / by on all peers; per-peer undo + remove + undo-of-remove
stay in sync; a late joiner gets the full build snapshot; build_save from a client is written once by the host;
peer leave removes the avatar/roster entry. Prints LAN_CHECK PASS / LAN_CHECK FAIL and writes
logs/agent_runs/lan_multiplayer_check.{json,md}. Always stops every Godot it started (even on failure).
"""
import argparse
import json
import os
import signal
import socket
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import GODOT, SLICE, Bridge  # noqa: E402

LOGDIR = os.path.join(SLICE, "logs", "agent_runs", "lan")
PROCS = []
RESULTS = []


def port_free(port, udp=False):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM if udp else socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def launch(name, agent_port, lan_args):
    log = os.path.join(LOGDIR, "%s.jsonl" % name)
    out = open(os.path.join(LOGDIR, "%s_godot.log" % name), "w")
    args = [GODOT, "--path", SLICE, "--headless", "--fixed-fps", "60", "--",
            "--agent-bridge", "--agent-port=%d" % agent_port, "--agent-fast", "--agent-log", log] + list(lan_args)
    p = subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
    PROCS.append((name, p))
    return p


def stop_all():
    for name, p in PROCS:
        if p.poll() is None:
            try:
                os.killpg(p.pid, signal.SIGTERM)
            except OSError:
                pass
    t0 = time.time()
    for name, p in PROCS:
        try:
            p.wait(max(0.5, 15 - (time.time() - t0)))
        except Exception:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass


def check(name, ok, detail=""):
    RESULTS.append({"check": name, "ok": bool(ok), "detail": detail})
    print("%s %s %s" % ("ok  " if ok else "FAIL", name, detail), flush=True)
    return ok


def lan(b, records=False):
    r = b.call("lan_status", records=records)
    assert r.get("ok"), r
    return r["result"]


def wait_for(desc, fn, timeout=60.0, every=0.25):
    t0 = time.time()
    last = None
    while time.time() - t0 < timeout:
        last = fn()
        if last[0]:
            return True, last[1], time.time() - t0
        time.sleep(every)
    return False, last[1] if last else None, time.time() - t0


def peer_by_name(st, name):
    for p in st["peers"]:
        if p["name"] == name:
            return p
    return None


def rec_key(r):
    return (r["id"], r["piece"], tuple(round(float(x), 3) for x in r["pos"]), round(float(r["rot_y"]), 3), r["by"])


def records(b):
    return [rec_key(r) for r in lan(b, True)["build"]["records"]]


def all_same(bridges, want_n=None):
    rs = [records(b) for b in bridges]
    same = all(r == rs[0] for r in rs)
    return (same and (want_n is None or len(rs[0]) == want_n)), rs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--enet", type=int, default=17777)
    ap.add_argument("--ports", default="19201,19202,19203,19204")
    args = ap.parse_args()
    os.makedirs(LOGDIR, exist_ok=True)
    ports = [int(x) for x in args.ports.split(",")]
    for p in ports:
        if not port_free(p):
            print("port %d busy - pick others with --ports" % p)
            return 2
    if not port_free(args.enet, udp=True):
        print("ENet UDP port %d busy - pick another with --enet" % args.enet)
        return 2
    join = "--lan-join=127.0.0.1:%d" % args.enet
    t_start = time.time()
    bridges = {}
    try:
        launch("lan_host", ports[0], ["--lan-host=%d" % args.enet, "--bot-name=gamer_grok", "--bot-color=#5ce1e6"])
        time.sleep(1.0)
        launch("lan_client_a", ports[1], [join, "--bot-name=client_a"])
        launch("lan_client_b", ports[2], ["--lan-join", "127.0.0.1:%d" % args.enet, "--bot-name", "client_b"])
        H, A, B = Bridge(ports[0]), Bridge(ports[1]), Bridge(ports[2])
        bridges = {"host": H, "client_a": A, "client_b": B}
        for nm, b in bridges.items():
            r = b.call("reset", seed=1, start="day1")
            check("reset %s" % nm, r.get("ok"), str(r.get("error", "")))
        # 1. everybody connected and sees everybody
        def three():
            sts = {nm: lan(b) for nm, b in bridges.items()}
            ok = all(s["connected"] and s["peer_count"] == 3 and s["avatars"] == 2 for s in sts.values())
            return ok, sts
        ok, sts, dt = wait_for("3 peers", three, 90)
        check("3 peers connected (counts + 2 avatars each)", ok, "%.1fs" % dt)
        names = {nm: sorted(p["name"] for p in s["peers"]) for nm, s in sts.items()}
        check("names match on every peer", all(n == ["client_a", "client_b", "gamer_grok"] for n in names.values()), json.dumps(names))
        check("roles/ids", sts["host"]["role"] == "host" and sts["host"]["peer_id"] == 1 and sts["client_a"]["role"] == "client" and sts["client_a"]["peer_id"] > 1, "")
        check("--bot-color honoured + slug colour deterministic", peer_by_name(sts["client_b"], "gamer_grok")["color"] == "#5ce1e6"
              and peer_by_name(sts["host"], "client_a")["color"] == peer_by_name(sts["client_b"], "client_a")["color"], "")
        check("obs.lan present in normal observations", "lan" in A.call("observe")["obs"], "")
        # 2. client A moves + turns; host and client B see it
        r = A.call("low", move=[0.0, -1.0], look=[0.9, 0.0], frames=90)
        check("client_a low move", r.get("ok"), str(r.get("result")))
        apos = r["obs"]["jules"]["pos"]
        ayaw = r["obs"]["jules"]["yaw"]

        def sees_a():
            out = {}
            ok = True
            for nm in ("host", "client_b"):
                p = peer_by_name(lan(bridges[nm]), "client_a")
                d = sum((p["pos"][i] - apos[i]) ** 2 for i in range(3)) ** 0.5
                out[nm] = {"pos": p["pos"], "yaw": p["yaw"], "anim": p["anim"], "dist": round(d, 3)}
                ok = ok and d < 0.05 and abs(p["yaw"] - ayaw) < 0.01
            return ok, out
        ok, seen, dt = wait_for("A replicated", sees_a, 20)
        check("host + client_b see client_a's new pos/yaw", ok, "a=%s yaw=%s seen=%s (%.1fs)" % (apos, ayaw, json.dumps(seen), dt))
        # 3. client A places a wall; host + client B get the same record
        base = [apos[0] + 7.0, apos[1], apos[2]]
        r = A.call("build_place", piece="wall", pos=base, rot=0)
        check("client_a build_place wall", r.get("ok") and r["result"].get("lan", {}).get("authority") == "host", json.dumps(r.get("result", r.get("error")))[:300])
        id_a = r["result"]["id"] if r.get("ok") else None
        ok, rs, dt = wait_for("sync1", lambda: all_same(bridges.values(), 1), 15)
        check("wall replicated to all 3 (id/piece/pos/rot/by)", ok and rs[0][0][0] == id_a and rs[0][0][4] == "agent:client_a", "%s (%.1fs)" % (rs[0], dt))
        # 4. client B places a floor elsewhere
        r = B.call("build_place", piece="floor", pos=[apos[0] - 9.0, apos[1], apos[2] + 9.0], rot=90)
        check("client_b build_place floor", r.get("ok"), json.dumps(r.get("result", r.get("error")))[:300])
        id_b = r["result"]["id"] if r.get("ok") else None
        ok, rs, dt = wait_for("sync2", lambda: all_same(bridges.values(), 2), 15)
        check("2 pieces in sync on all 3", ok, "%s" % rs[0])
        # blocked placement is refused by validation (overlap with A's wall)
        r = B.call("build_place", piece="wall", pos=base, rot=0)
        check("overlapping place is blocked", not r.get("ok") and r["error"]["code"] == "blocked", json.dumps(r.get("error"))[:200])
        # 5. client A undo (its own wall), then remove B's floor, then undo that remove (floor comes back, same id)
        r = A.call("build_undo")
        check("client_a undo -> its wall removed", r.get("ok") and r["result"].get("id") == id_a and r["result"].get("undid") == "place", json.dumps(r.get("result", r.get("error")))[:200])
        ok, rs, dt = wait_for("sync3", lambda: all_same(bridges.values(), 1), 15)
        check("after undo: only B's floor, all 3 in sync", ok and rs[0][0][0] == id_b, "%s" % rs[0])
        r = A.call("build_remove", id=id_b)
        check("client_a removes client_b's floor", r.get("ok"), json.dumps(r.get("result", r.get("error")))[:200])
        ok, rs, dt = wait_for("sync4", lambda: all_same(bridges.values(), 0), 15)
        check("after remove: 0 pieces on all 3", ok, "%s" % rs)
        r = A.call("build_undo")
        check("client_a undo of the remove -> floor back", r.get("ok") and r["result"].get("undid") == "remove", json.dumps(r.get("result", r.get("error")))[:200])
        ok, rs, dt = wait_for("sync5", lambda: all_same(bridges.values(), 1), 15)
        check("floor restored with the same id + by tag on all 3", ok and rs[0][0][0] == id_b and rs[0][0][4] == "agent:client_b", "%s" % rs[0])
        r = H.call("build_place", piece="ramp", pos=[apos[0] + 7.0, apos[1], apos[2] - 9.0], rot=180)
        check("host build_place ramp", r.get("ok"), json.dumps(r.get("result", r.get("error")))[:200])
        r = B.call("build_undo")
        check("client_b undo is per-peer (undoes B's own floor place, not A's ops)", r.get("ok") and r["result"].get("id") == id_b, json.dumps(r.get("result", r.get("error")))[:200])
        r = A.call("build_place", piece="roof", pos=[apos[0] - 9.0, apos[1], apos[2] - 9.0], rot=0)
        check("client_a build_place roof", r.get("ok"), json.dumps(r.get("result", r.get("error")))[:200])
        ok, rs, dt = wait_for("sync6", lambda: all_same(bridges.values(), 2), 15)
        check("ramp(host) + roof(A) in sync on all 3", ok, "%s" % rs[0])
        final_before_late = rs[0]
        # 6. client B leaves; host + A drop it
        B.call("quit")
        B.close()
        del bridges["client_b"]

        def b_gone():
            sts = {nm: lan(b) for nm, b in bridges.items()}
            return all(s["peer_count"] == 2 and s["avatars"] == 1 and peer_by_name(s, "client_b") is None for s in sts.values()), sts
        ok, sts, dt = wait_for("B left", b_gone, 20)
        check("client_b leave: roster + avatar removed on host and client_a", ok, "%.1fs" % dt)
        # 7. late joiner gets the whole build
        launch("lan_client_late", ports[3], [join, "--bot-name=late_bot"])
        L = Bridge(ports[3])
        bridges["late_bot"] = L
        r = L.call("reset", seed=1, start="day1")
        check("reset late_bot", r.get("ok"), "")
        ok, sts, dt = wait_for("late joined", lambda: (lambda s: (s["connected"] and s["peer_count"] == 3, s))(lan(L)), 60)
        check("late_bot connected (3 peers)", ok, "%.1fs" % dt)
        ok, rs, dt = wait_for("late sync", lambda: all_same(bridges.values(), 2), 20)
        check("late joiner snapshot == host build (2 pieces, same records)", ok and rs[0] == final_before_late, "%s" % rs[-1])
        # 8. build_save from a client: written once, by the host
        r = A.call("build_save", slot="lan_check")
        res = r.get("result", {})
        path = res.get("abs_path", "")
        saved = None
        if path and os.path.exists(path):
            with open(path) as f:
                saved = json.load(f)
        check("build_save from client_a written by host", r.get("ok") and res.get("saved_by") == "host" and saved is not None
              and saved["count"] == 2 and [p["id"] for p in saved["pieces"]] == [x[0] for x in final_before_late], "%s count=%s" % (path, res.get("count")))
        # 9. a post-save op still reaches the late joiner
        r = L.call("build_place", piece="wall", pos=[apos[0] + 15.0, apos[1], apos[2] + 15.0], rot=90)
        check("late_bot build_place", r.get("ok"), json.dumps(r.get("result", r.get("error")))[:200])
        ok, rs, dt = wait_for("sync7", lambda: all_same(bridges.values(), 3), 15)
        check("3 pieces in sync on host, client_a, late_bot", ok, "%s" % rs[0])
        # 10. scene reloads keep the shared build: host reset (authority log survives) + client reset (re-snapshot)
        r = H.call("reset", seed=1, start="day1")
        check("host reset mid-session", r.get("ok"), "")
        r = A.call("reset", seed=1, start="day1")
        check("client_a reset mid-session", r.get("ok"), "")
        ok, rs, dt = wait_for("sync8", lambda: all_same(bridges.values(), 3), 20)
        check("after host + client resets: same 3 pieces on all peers", ok, "%s" % rs[0])
        ok, sts, dt = wait_for("still 3", lambda: (lambda s: (all(x["peer_count"] == 3 and x["avatars"] == 2 for x in s), s))([lan(b) for b in bridges.values()]), 30)
        check("after resets: 3 peers + 2 avatars each", ok, "%.1fs" % dt)
        for nm, b in list(bridges.items()):
            try:
                b.call("quit")
                b.close()
            except Exception:
                pass
    except Exception as e:  # noqa: BLE001
        check("harness", False, repr(e))
    finally:
        stop_all()
    fails = [r for r in RESULTS if not r["ok"]]
    verdict = "PASS" if not fails and RESULTS else "FAIL"
    rep = {"verdict": verdict, "checks": RESULTS, "wall_s": round(time.time() - t_start, 1), "enet_port": args.enet, "bridge_ports": ports}
    os.makedirs(os.path.join(SLICE, "logs", "agent_runs"), exist_ok=True)
    with open(os.path.join(SLICE, "logs", "agent_runs", "lan_multiplayer_check.json"), "w") as f:
        json.dump(rep, f, indent=1)
    with open(os.path.join(SLICE, "logs", "agent_runs", "lan_multiplayer_check.md"), "w") as f:
        f.write("# LAN multiplayer check - %s\n\n%d checks, %d failed, %.1f s wall. Godot logs: logs/agent_runs/lan/\n\n" % (verdict, len(RESULTS), len(fails), rep["wall_s"]))
        for r in RESULTS:
            f.write("- %s %s %s\n" % ("ok" if r["ok"] else "**FAIL**", r["check"], r["detail"][:300]))
    print("LAN_CHECK %s (%d/%d checks, %.1fs)" % (verdict, len(RESULTS) - len(fails), len(RESULTS), rep["wall_s"]))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
