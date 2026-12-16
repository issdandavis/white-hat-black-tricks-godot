#!/usr/bin/env python3
"""Demo: 3 builder agents build the "Harbor Mini" test town in parallel processes, with contention.

What it proves (and checks automatically, exit 1 if any check fails):
  * no lost ops: every op an agent was told was committed is in the logs, exactly once
  * no corruption: every region log's hash chain verifies; seq numbers have no gaps
  * leases work: an intruder can't claim or write a held region; a dead agent's lease expires and is
    taken over; two agents fighting over the same border are serialised by the seam lease
  * idempotent retries: a blind re-send of a committed batch (same op_ids) adds nothing
  * the result validates (0 errors), and rollback + diff work
Outputs (default demo/demo_output/): the world, DEMO_REPORT.md/.json, test_town_preview.png and,
with --export-to, a Godot export (+ a copy of the preview) there.

Usage: python3 demo/run_demo.py [--out DIR] [--export-to DIR] [--keep]
"""
import argparse
import json
import multiprocessing as mp
import os
import random
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from world_build import World, WBError, init_world  # noqa: E402
from world_build import assets as A  # noqa: E402
from world_build import diff as D  # noqa: E402
from world_build import export_godot as X  # noqa: E402
from world_build import oplog as L  # noqa: E402
from world_build import npc_refs  # noqa: E402
from world_build import preview as PV  # noqa: E402
from world_build import validate as V  # noqa: E402
import test_town  # noqa: E402

ASSET_ROOT = "/workspace/college-hacker-game/art-work"
CTX = mp.get_context("fork")


def log(events, agent, msg, **kw):
    e = {"t": round(time.time(), 3), "agent": agent, "msg": msg}
    e.update(kw)
    events.append(e)
    print(f"[{agent:15}] {msg}", flush=True)


def claim_with_retry(w, agent, rid, events, timeout=20):
    t0, tries = time.monotonic(), 0
    while True:
        tries += 1
        try:
            w.claim(agent, rid, ttl=60)
            log(events, agent, f"claimed {rid}" + (f" after {tries} tries" if tries > 1 else ""), tries=tries)
            return tries
        except WBError as e:
            if e.code != "lease_conflict" or time.monotonic() - t0 > timeout:
                raise
            if tries == 1:
                log(events, agent, f"{rid} busy ({e.message}); waiting", conflict="lease")
            time.sleep(0.1)


def builder(world_dir, agent, steps, barrier, q):
    random.seed(agent)
    w = World(world_dir)
    events, committed, dup, stats = [], [], [], {"seam_conflicts": 0, "lease_conflicts": 0, "batches": 0}
    held, batches = set(), {}
    try:
        for st in steps:
            if "probe_claim" in st:
                try:
                    w.claim(agent, st["probe_claim"], ttl=60)
                    held.add(st["probe_claim"])
                    log(events, agent, f"probe: claimed {st['probe_claim']} straight away")
                except WBError as e:
                    stats["lease_conflicts"] += 1
                    log(events, agent, f"probe: {st['probe_claim']} refused ({e.message})", conflict="lease")
                continue
            if "barrier" in st:
                log(events, agent, f"waiting at barrier '{st['barrier']}' to race the neighbour")
                barrier.wait(30)
                continue
            if "replay" in st:
                ops = batches[st["replay"]]
                r = w.submit(agent, ops["ops"], region=ops["region"])
                d = [x for x in r["results"] if x.get("duplicate")]
                dup.extend(x["op_id"] for x in d)
                log(events, agent, f"crash-retry of '{st['replay']}': {len(d)}/{len(ops['ops'])} ops already applied, "
                    f"nothing duplicated", replay=True)
                continue
            rid = st["region"]
            if rid not in held:
                tries = claim_with_retry(w, agent, rid, events)
                stats["lease_conflicts"] += tries - 1
                held.add(rid)
            ops = []
            for i, op in enumerate(st["ops"]):
                op = dict(op)
                op["op_id"] = f"{agent}.{rid}.{st['label']}.{i}"
                ops.append(op)
            batches[st["label"]] = {"region": rid, "ops": ops}
            t0, tries = time.monotonic(), 0
            while True:
                tries += 1
                try:
                    r = w.submit(agent, ops, region=rid)
                    break
                except WBError as e:
                    if e.code != "seam_conflict" or time.monotonic() - t0 > 30:
                        raise
                    stats["seam_conflicts"] += 1
                    if tries == 1:
                        log(events, agent, f"{st['label']}: {e.message}; backing off", conflict="seam")
                    time.sleep(random.uniform(0.02, 0.08))
            stats["batches"] += 1
            committed.extend(x["op_id"] for x in r["results"] if not x.get("duplicate"))
            log(events, agent, f"{rid} {st['label']}: {len(ops)} ops -> seq {r['head_seq']}"
                + (f" (seams {', '.join(s[5:] for s in r['seams'])})" if r["seams"] else "")
                + (f" after {tries} tries" if tries > 1 else ""))
            if r["seams"]:
                time.sleep(st.get("hold_s", 0))
                w.release(agent, rid, seams_only=True)   # border work done: let the neighbour in
            w.heartbeat(agent)
        for rid in sorted(held):
            w.release(agent, rid)
        log(events, agent, f"done; released {', '.join(sorted(held))}")
        q.put({"agent": agent, "ok": True, "committed": committed, "duplicates": dup, "events": events, "stats": stats})
    except Exception as e:  # noqa: BLE001 - report every failure to the parent
        q.put({"agent": agent, "ok": False, "error": f"{type(e).__name__}: {e}", "committed": committed,
               "events": events, "stats": stats})


def intruder(world_dir, q, ready):
    w = World(world_dir)
    events = []
    ready.wait(30)
    out = {"agent": "intruder", "ok": True, "committed": [], "events": events, "refusals": []}
    try:
        w.claim("intruder", "r1_0", ttl=60)
        out["refusals"].append("claim r1_0 unexpectedly WON")
        out["ok"] = False
    except WBError as e:
        out["refusals"].append(e.code)
        log(events, "intruder", f"claim r1_0 refused: {e.message}")
    try:
        w.submit("intruder", {"type": "place", "asset": "builtin:crate", "pos": [60, 0, 30]}, region="r1_0")
        out["refusals"].append("write to r1_0 unexpectedly WON")
        out["ok"] = False
    except WBError as e:
        out["refusals"].append(e.code)
        log(events, "intruder", f"write to r1_0 refused: {e.message}")
    q.put(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(HERE, "demo_output"))
    ap.add_argument("--export-to", help="also write the Godot export here (e.g. college-hacker-game/tools/world_build_godot)")
    ap.add_argument("--asset-root", default=ASSET_ROOT)
    a = ap.parse_args(argv)
    t_start = time.time()
    wdir = os.path.join(a.out, "world")
    if os.path.exists(wdir):
        shutil.rmtree(wdir)   # the demo world is always rebuilt from scratch (it lives in the demo's own folder)
    os.makedirs(a.out, exist_ok=True)
    catalog = {k: v for k, v in A.scan(a.asset_root).items() if v and k.startswith("props/")}
    w = init_world(wdir, name="harbor_mini", cols=3, rows=2, region_size=40.0, seam_width=4.0, min_clearance=0.5,
                   npc_per_region=8, npc_total=30, asset_root=a.asset_root, assets=catalog, seam_ttl=10,
                   extra={"npc_registry": "agentic_npc" if npc_refs.agentic_npc_archetypes() else "auto",
                          "godot": {"multimesh_threshold": 4,
                                    "asset_res_prefix": "res://world_build/assets/"}})
    with open(os.path.join(wdir, "rules", "art_direction.json"), "w") as f:
        json.dump(test_town.STYLE_RULES, f, indent=2)
    main_events = []
    # a "ghost" builder grabbed r2_1 with a short lease and then died (never heartbeats)
    w.claim("ghost_builder", "r2_1", ttl=1.5)
    log(main_events, "director", "ghost_builder holds r2_1 for 1.5 s and then dies (no heartbeat)")

    q, barrier, ready = CTX.Queue(), CTX.Barrier(2), CTX.Event()
    procs = [CTX.Process(target=builder, args=(wdir, ag, steps, barrier, q), name=ag)
             for ag, steps in test_town.PLANS.items()]
    procs.append(CTX.Process(target=intruder, args=(wdir, q, ready), name="intruder"))
    for p in procs:
        p.start()
    # let the intruder go once plaza_builder holds r1_0
    t0 = time.monotonic()
    while time.monotonic() - t0 < 20:
        if World(wdir).status()["regions"]["r1_0"]["holder"] == "plaza_builder":
            break
        time.sleep(0.02)
    ready.set()
    results = []
    for _ in procs:
        results.append(q.get(timeout=120))
    for p in procs:
        p.join(30)
    by = {r["agent"]: r for r in results}

    checks = {}
    # 1. every agent finished
    checks["all_agents_finished"] = all(r["ok"] for r in results)
    # 2. integrity
    ver = w.verify()
    checks["hash_chains_verify"] = all(v["ok"] for v in ver.values())
    # 3. no lost / duplicated ops
    in_logs = []
    for rid in w.cfg.region_ids():
        in_logs += [(r["op_id"], r["agent"]) for r in L.read_records(w.log_path(rid))]
    log_ids = [i for i, _ in in_logs]
    committed = [c for r in results for c in r["committed"]]
    checks["no_duplicate_ops"] = len(log_ids) == len(set(log_ids))
    checks["no_lost_ops"] = sorted(log_ids) == sorted(committed)
    checks["ops_attributed_to_right_agent"] = all(i.split(".")[0] == ag for i, ag in in_logs)
    planned = sum(len(s.get("ops", [])) for steps in test_town.PLANS.values() for s in steps)
    checks["every_planned_op_landed"] = len(log_ids) == planned
    # 4. contention outcomes
    checks["intruder_refused"] = by["intruder"]["refusals"] == ["lease_conflict", "not_lease_holder"]
    checks["dead_lease_taken_over"] = any("r2_1" in e["msg"] and "refused" in e["msg"] for e in by["campus_builder"]["events"]) \
        and any(e["msg"].startswith("claimed r2_1") for e in by["campus_builder"]["events"])
    seam_fights = sum(r["stats"].get("seam_conflicts", 0) for r in results if "stats" in r)
    checks["seam_contention_happened_and_resolved"] = seam_fights > 0 and checks["all_agents_finished"]
    checks["crash_retry_not_duplicated"] = len(by["campus_builder"].get("duplicates", [])) == 4
    # 5. validation
    snap = w.snapshot(name="demo_built")
    issues = V.validate_snapshot(w, snap)
    summ = V.summarize(issues)
    checks["world_validates_with_0_errors"] = summ["errors"] == 0
    # 6. rollback + diff
    w.claim("director", "r1_0", ttl=30)
    w.submit("director", {"type": "place", "asset": "builtin:crate", "pos": [62, 0, 14], "id": "oops_crate",
                          "tags": ["prop"]})
    oops = w.snapshot(write=False)
    head_before = snap["regions"]["r1_0"]["head_seq"]
    w.rollback("director", "r1_0", head_before)
    w.release("director")
    d1 = D.diff_snapshots(snap, oops)
    d2 = D.diff_snapshots(snap, w.snapshot(write=False))
    checks["diff_sees_oops"] = d1["regions"].get("r1_0", {}).get("entities", {}).get("added") == ["oops_crate"]
    checks["rollback_restores_state"] = d2["totals"] == {"added": 0, "removed": 0, "changed": 0}
    final = w.snapshot(name="demo_final")
    png = os.path.join(a.out, "test_town_preview.png")
    pv = PV.render(final, w.cfg, png, px_per_m=8,
                   title="HARBOR MINI  BUILT BY 3 AGENTS IN PARALLEL  (3X2 REGIONS OF 40M)",
                   holders={"r0_0": "CAFE_BUILDER", "r0_1": "CAFE_BUILDER", "r1_0": "PLAZA_BUILDER",
                            "r1_1": "PLAZA_BUILDER", "r2_0": "CAMPUS_BUILDER", "r2_1": "CAMPUS_BUILDER"})
    export = None
    if a.export_to:
        export = X.export(final, w.cfg, a.export_to)
        shutil.copy2(png, os.path.join(a.export_to, "test_town_preview.png"))
    elapsed = time.time() - t_start
    ok = all(checks.values())
    report = {"ok": ok, "elapsed_s": round(elapsed, 2), "checks": checks, "validation": summ,
              "issues": issues, "ops_in_logs": len(log_ids), "planned_ops": planned,
              "heads": {k: v["head_seq"] for k, v in ver.items()}, "seam_conflicts": seam_fights,
              "agents": {r["agent"]: {"ok": r["ok"], "committed": len(r["committed"]), "stats": r.get("stats"),
                                      "error": r.get("error")} for r in results},
              "events": sorted(main_events + [e for r in results for e in r["events"]], key=lambda e: e["t"]),
              "preview": pv, "export": export, "world_dir": wdir}
    with open(os.path.join(a.out, "DEMO_REPORT.json"), "w") as f:
        json.dump(report, f, indent=2)
    md = ["# world_build demo: 3 agents build Harbor Mini in parallel", "",
          f"Result: **{'PASS' if ok else 'FAIL'}** in {elapsed:.1f} s. {len(log_ids)} ops in the logs "
          f"(planned {planned}), {seam_fights} seam conflicts resolved by back-off, validation: "
          f"{summ['errors']} errors, {summ['warnings']} warnings.", "", "## Checks", ""]
    md += [f"- {'PASS' if v else 'FAIL'} {k}" for k, v in checks.items()]
    md += ["", "## Timeline", ""]
    t0 = report["events"][0]["t"] if report["events"] else 0
    md += [f"- +{e['t'] - t0:5.2f}s `{e['agent']}` {e['msg']}" for e in report["events"]]
    if issues:
        md += ["", "## Validation notes", ""] + [f"- {i['severity']} {i['rule']} {i.get('region') or ''}: {i['message']}" for i in issues]
    md += ["", f"Preview: `{png}`", f"World: `{wdir}`"]
    if export:
        md.append(f"Godot export: `{os.path.join(a.export_to, 'world_build')}`")
    with open(os.path.join(a.out, "DEMO_REPORT.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(f"{'PASS' if v else 'FAIL'} {k}" for k, v in checks.items()))
    print(f"{'DEMO PASS' if ok else 'DEMO FAIL'}: {len(log_ids)} ops, {seam_fights} seam conflicts, "
          f"validation {summ['errors']} errors / {summ['warnings']} warnings, preview {png}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
