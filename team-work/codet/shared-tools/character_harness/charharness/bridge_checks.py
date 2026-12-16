"""Scripted AgentBridge probes + the 'never follows Jules' independence test, run through BridgeClient."""
from __future__ import annotations

import copy
from typing import Any, Dict, List

from .bridge import BridgeClient, BridgeError, InProcessTransport, SimAgentBridge, TcpTransport, serve_tcp
from .checks import Check, _ok
from .runner import Context, run_python


def _has(nearby: List[Dict[str, Any]], token: str) -> bool:
    return any(token.lower() in (e["id"] + " " + e["name"]).lower() for e in nearby if e["kind"] == "person")


def run_probes(ctx: Context, spec: Dict[str, Any], seed: int, start: str, client: BridgeClient, label: str) -> List[Check]:
    out: List[Check] = []
    probes = spec.get("bridge", {}).get("probes", [])
    for pr in probes:
        name = f"bridge.probe.{pr['id']} [{label}]"
        try:
            client.wait_until(pr["at"])
            if pr.get("go_to"):
                client.go_to(pr["go_to"])
            obs = client.observe()["obs"]
        except (BridgeError, ValueError) as e:
            out.append(_ok("bridge", name, False, str(e)))
            continue
        ex, problems = pr["expect"], []
        if "nearby_has" in ex and not _has(obs["nearby"], ex["nearby_has"]):
            problems.append(f"{ex['nearby_has']!r} not in nearby {[e['id'] for e in obs['nearby']]}")
        if "nearby_lacks" in ex and _has(obs["nearby"], ex["nearby_lacks"]):
            problems.append(f"{ex['nearby_lacks']!r} unexpectedly nearby at {obs['clock']}")
        if "npc" in ex:
            xs = obs.get("x_npcs")
            if xs is None:
                problems = problems   # live bridge: no NPC introspection; skipped
            else:
                n = xs[0]
                for k, v in ex["npc"].items():
                    if n.get(k) != v:
                        problems.append(f"x_npcs.{k} = {n.get(k)!r}, expected {v!r}")
        out.append(_ok("bridge", name, not problems, f"D{obs['day']} {obs['clock']}: ok" if not problems else "; ".join(problems)))
    return out


def protocol_checks(ctx: Context, client: BridgeClient, label: str) -> List[Check]:
    out: List[Check] = []
    h = client.hello()["result"]
    out.append(_ok("bridge", f"bridge.protocol.hello [{label}]", h["protocol"] == "wbt-agent/1" and "wait" in h["actions"], f"{h['protocol']} actions={h['actions']}"))
    bad = client.raw("{not json")
    out.append(_ok("bridge", f"bridge.protocol.malformed_line [{label}]", bad["ok"] is False and bad["error"]["code"] == "bad_json", str(bad["error"])))
    unk = client.request("fly", strict=False)
    out.append(_ok("bridge", f"bridge.protocol.unknown_action [{label}]", unk["ok"] is False and unk["error"]["code"] == "unknown_action", str(unk["error"])))
    stub = client.request("attack", strict=False)
    out.append(_ok("bridge", f"bridge.protocol.stub_not_available [{label}]", stub["error"]["code"] == "not_available", str(stub["error"])))
    badw = client.request("wait", strict=False)
    out.append(_ok("bridge", f"bridge.protocol.bad_args [{label}]", badw["ok"] is False and badw["error"]["code"] == "bad_args", str(badw["error"])))
    pl = client.places()["result"]
    ids = {p["id"] for p in pl["places"]}
    out.append(_ok("bridge", f"bridge.protocol.places_catalog [{label}]", ids == set(ctx.world.places) and len(pl["objects"]) == len(ctx.world.objects),
                   f"{len(ids)} places, {len(pl['objects'])} objects"))
    o = client.observe()["obs"]
    need = {"schema_version", "step", "sim_s", "day", "clock", "minute", "place", "jules", "nearby", "dialogue", "events"}
    out.append(_ok("bridge", f"bridge.protocol.observation_schema [{label}]", need <= set(o) and o["schema_version"] == 1, f"missing {sorted(need - set(o))}"))
    return out


def independence_check(ctx: Context, spec: Dict[str, Any], seed: int, start: str) -> Check:
    """HARD RULE: NPCs never follow Jules. Run two sessions with the same seed: Jules stands still in one and chases the NPC
    around the world (go_to, talk, wait) in the other. The NPC's whole trajectory must be identical."""
    npc_id = ctx.primary["id"]

    def trajectory(chase: bool) -> List[Any]:
        a = SimAgentBridge(ctx, seed=seed, mode="core", start=start)
        c = BridgeClient(InProcessTransport(a))
        traj = []
        for step in range(48):                     # 8 game hours in 10-minute slices
            if chase:
                tgt = a.brains[npc_id].current_place()
                c.go_to(tgt)                        # Jules walks to wherever the NPC is going
                if step % 3 == 0:
                    try:
                        c.talk(a.brains[npc_id].d["identity"]["engine_name"])
                    except BridgeError:
                        pass
                c.go_to(ctx.world.place_ids[(step * 7) % len(ctx.world.place_ids)])   # and wanders off
            else:
                pass
            # advance to the next slice boundary on the shared clock
            cur = c.observe()["obs"]
            now = (cur["day"] - 1) * 1440 + cur["minute"]
            nxt = ((now // 10) + 1) * 10
            c.wait(nxt - now)
            b = a.brains[npc_id]
            traj.append((a.abs_min, b.location, b.goal, b.doing, b.obj["id"] if b.obj else "", round(b.needs["energy"], 4)))
        return traj

    still, chased = trajectory(False), trajectory(True)
    # the two runs advance the clock at different moments; compare by clock time
    s = {t[0]: t[1:] for t in still}
    c = {t[0]: t[1:] for t in chased}
    common = sorted(set(s) & set(c))
    diff = [t for t in common if s[t] != c[t]]
    return _ok("bridge", "bridge.independence.npc_ignores_jules", bool(common) and not diff,
               f"{len(common)} shared clock times compared: identical NPC state" if not diff else f"state diverged at abs minute {diff[0]}: {s[diff[0]]} vs {c[diff[0]]}")


def check_bridge(ctx: Context, spec: Dict[str, Any], seed: int, start: str) -> List[Check]:
    out: List[Check] = []
    bstart = spec.get("bridge", {}).get("start", "D1 06:00")
    # in-process
    a = SimAgentBridge(ctx, seed=seed, mode="core", start=bstart)
    c = BridgeClient(InProcessTransport(a))
    out += protocol_checks(ctx, c, "in-process")
    c.reset(seed, start=bstart)
    out += run_probes(ctx, spec, seed, bstart, c, "in-process")
    # same probes over a real TCP socket (127.0.0.1), fresh session
    a2 = SimAgentBridge(ctx, seed=seed, mode="core", start=bstart)
    srv, port = serve_tcp(a2, 0)
    try:
        t = TcpTransport("127.0.0.1", port, timeout=30)
        c2 = BridgeClient(t)
        out += run_probes(ctx, spec, seed, bstart, c2, "tcp")
        # determinism over the bridge: same seed twice -> same observation stream
        c2.reset(seed, start=bstart)
        o1 = [c2.wait(60)["obs"]["x_npcs"] for _ in range(6)]
        c2.reset(seed, start=bstart)
        o2 = [c2.wait(60)["obs"]["x_npcs"] for _ in range(6)]
        out.append(_ok("bridge", "bridge.determinism.same_seed_same_observations", o1 == o2, "6 hourly observations identical after reset(seed)"))
        t.close()
    finally:
        srv.shutdown()
        srv.server_close()
    if spec.get("bridge", {}).get("independence", True):
        out.append(independence_check(ctx, spec, seed, bstart))
    # bridge timeline == offline timeline (the adapter is just a window on the same sim)
    a3 = SimAgentBridge(ctx, seed=seed, mode="core", start=bstart)
    c3 = BridgeClient(InProcessTransport(a3))
    tl = run_python(ctx, seed, 1, bstart, "core")
    rows = {r["tick"]: r for r in tl.for_npc(ctx.primary["id"])}
    bad = []
    for k in range(1, 40):
        c3.wait(10)
        r = rows[k]
        x = c3.observe()["obs"]["x_npcs"][0]
        if (x["place"], x["goal"] or "", x["doing"], x["object"]) != (r["location"], r["goal"], r["doing"], r["object"]):
            bad.append((r["t"], x, r["location"]))
            break
    out.append(_ok("bridge", "bridge.matches_offline_simulation", not bad, "first 40 ticks identical to run_python" if not bad else str(bad[0])))
    return out
