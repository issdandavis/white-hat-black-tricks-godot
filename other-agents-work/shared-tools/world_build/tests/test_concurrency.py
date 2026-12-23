"""Real multi-process tests: claim races, many writers on one log, parallel regions, seam fights."""
import multiprocessing as mp
import time

import pytest

from world_build import World, WBError
from world_build import oplog as L

CTX = mp.get_context("fork")


def _claim(world_dir, agent, barrier, q):
    w = World(world_dir)
    barrier.wait()
    try:
        w.claim(agent, "r0_0", ttl=60)
        q.put((agent, "won"))
    except WBError as e:
        q.put((agent, e.code))


def test_claim_race_has_exactly_one_winner(world):
    n = 12
    b, q = CTX.Barrier(n), CTX.Queue()
    ps = [CTX.Process(target=_claim, args=(world.dir, f"agent{i}", b, q)) for i in range(n)]
    [p.start() for p in ps]
    [p.join(30) for p in ps]
    res = [q.get(timeout=5) for _ in range(n)]
    winners = [a for a, r in res if r == "won"]
    assert len(winners) == 1
    assert all(r == "lease_conflict" for a, r in res if a not in winners)
    assert World(world.dir).status()["regions"]["r0_0"]["holder"] == winners[0]


def _writer(world_dir, agent, region, base_x, base_z, k, n_ops, barrier, q):
    w = World(world_dir)
    barrier.wait()
    done = []
    for i in range(n_ops):
        x = base_x + 1 + (i % 4) * 0.5 + (k % 2) * 2.5
        z = base_z + 3.5 + (i // 4) * 0.5 + (k // 2) * 3.0 + 0.0
        op = {"type": "place", "asset": "builtin:crate", "pos": [x, 0, z], "solid": False,
              "op_id": f"{agent}-{k}-{i}", "tags": ["prop"]}
        for attempt in range(50):
            try:
                r = w.submit(agent, op, region=region)
                done.append(r["results"][0]["op_id"])
                break
            except WBError as e:
                if e.code != "lock_timeout":
                    q.put(("error", f"{e.code}: {e.message}"))
                    return
    q.put(("ok", done))


def test_many_processes_one_region_no_lost_or_duplicated_ops(world):
    world.claim("crew", "r1_1", ttl=120)
    nproc, n_ops = 8, 25
    b, q = CTX.Barrier(nproc), CTX.Queue()
    ps = [CTX.Process(target=_writer, args=(world.dir, "crew", "r1_1", 20, 20, k, n_ops, b, q)) for k in range(nproc)]
    [p.start() for p in ps]
    [p.join(120) for p in ps]
    out = [q.get(timeout=5) for _ in range(nproc)]
    assert all(s == "ok" for s, _ in out), out
    committed = [op for _, ops in out for op in ops]
    recs = L.read_records(world.log_path("r1_1"))
    seq, _ = L.verify_records(recs)
    assert seq == nproc * n_ops == len(committed)
    assert sorted(r["op_id"] for r in recs) == sorted(committed)  # none lost, none doubled
    assert len(World(world.dir).region_state("r1_1")["entities"]) == nproc * n_ops


def _region_agent(world_dir, agent, region, n_ops, barrier, q):
    w = World(world_dir)
    w.claim(agent, region, ttl=120)
    x0, z0, _, _ = w.cfg.bounds(region)
    barrier.wait()
    ok = 0
    for i in range(n_ops):
        # interior only (seam band is 3 m): x0+4..x0+16
        x = x0 + 4 + (i % 12)
        z = z0 + 4 + (i // 12) * 1.2
        w.submit(agent, {"type": "place", "asset": "builtin:planter", "pos": [x, 0, z], "footprint": [0.8, 0.8],
                         "op_id": f"{agent}-{i}"})
        if i % 10 == 0:
            w.heartbeat(agent)
        ok += 1
    w.release(agent, region)
    q.put((agent, region, ok))


def test_parallel_agents_on_different_regions(world):
    regions = ["r0_0", "r1_0", "r2_0", "r0_1", "r1_1", "r2_1"]
    b, q = CTX.Barrier(len(regions)), CTX.Queue()
    ps = [CTX.Process(target=_region_agent, args=(world.dir, f"builder{i}", r, 40, b, q))
          for i, r in enumerate(regions)]
    [p.start() for p in ps]
    [p.join(120) for p in ps]
    res = [q.get(timeout=5) for _ in regions]
    assert sorted(r for _, r, n in res) == sorted(regions) and all(n == 40 for _, _, n in res)
    w = World(world.dir)
    assert all(v["ok"] and v["head_seq"] == 40 for v in w.verify().values())
    for i, r in enumerate(regions):
        assert {x["agent"] for x in w.records(r)} == {f"builder{i}"}
    assert all(v["holder"] is None for v in w.status()["regions"].values())


def _seam_fighter(world_dir, agent, region, x, barrier, q, hold_s):
    w = World(world_dir)
    barrier.wait()
    t0 = time.monotonic()
    tries = 0
    while True:
        tries += 1
        try:
            w.submit(agent, {"type": "place", "asset": "builtin:crate", "pos": [x, 0, 10], "op_id": f"{agent}-seam"})
            time.sleep(hold_s)            # pretend to do more border work
            w.release(agent, region, seams_only=True)
            q.put((agent, "placed", tries, time.monotonic() - t0))
            return
        except WBError as e:
            if e.code != "seam_conflict":
                q.put((agent, e.code, tries, 0))
                return
            if time.monotonic() - t0 > 20:
                q.put((agent, "gave_up", tries, 0))
                return
            time.sleep(0.02)


def test_two_agents_fight_over_a_border(world):
    world.claim("west", "r0_0", ttl=120)
    world.claim("east", "r1_0", ttl=120)
    b, q = CTX.Barrier(2), CTX.Queue()
    ps = [CTX.Process(target=_seam_fighter, args=(world.dir, "west", "r0_0", 18.5, b, q, 0.3)),
          CTX.Process(target=_seam_fighter, args=(world.dir, "east", "r1_0", 21.5, b, q, 0.3))]
    [p.start() for p in ps]
    [p.join(60) for p in ps]
    res = sorted([q.get(timeout=5) for _ in ps])
    assert all(r[1] == "placed" for r in res), res
    # exactly one got the seam first time; the other had to wait for the release
    assert sorted(r[2] == 1 for r in res) == [False, True]
    w = World(world.dir)
    assert len(w.records("r0_0")) == 1 and len(w.records("r1_0")) == 1


def _border_spammer(world_dir, agent, region, xs, barrier, q):
    w = World(world_dir)
    barrier.wait()
    placed, conflicts, rejected = 0, 0, 0
    for i, x in enumerate(xs):
        try:
            w.submit(agent, {"type": "place", "asset": "builtin:crate", "pos": [x, 0, 1.5 + i * 1.2],
                             "op_id": f"{agent}-{i}"})
            placed += 1
            w.release(agent, region, seams_only=True)
        except WBError as e:
            if e.code == "seam_conflict":
                conflicts += 1
            elif e.code == "op_rejected" and "min clearance" in e.message:
                rejected += 1
            else:
                q.put((agent, "error", e.message))
                return
    q.put((agent, placed, conflicts, rejected))


def test_border_contention_never_corrupts_or_violates_clearance(world):
    """Both sides hammer the same seam; whatever lands must still respect clearance across the border."""
    world.claim("west", "r0_0", ttl=120)
    world.claim("east", "r1_0", ttl=120)
    b, q = CTX.Barrier(2), CTX.Queue()
    xs_w = [19.2] * 14   # east edge at 19.7
    xs_e = [20.6] * 14   # west edge at 20.1: only 0.4 m from a west crate in the same row (min 0.5)
    ps = [CTX.Process(target=_border_spammer, args=(world.dir, "west", "r0_0", xs_w, b, q)),
          CTX.Process(target=_border_spammer, args=(world.dir, "east", "r1_0", xs_e, b, q))]
    [p.start() for p in ps]
    [p.join(60) for p in ps]
    res = [q.get(timeout=5) for _ in ps]
    assert all(r[1] != "error" for r in res), res
    placed = sum(r[1] for r in res)
    assert 1 <= placed <= 14                     # never two crates in one row: the loser was refused
    assert placed + sum(r[2] + r[3] for r in res) == 28  # every attempt is accounted for
    w = World(world.dir)
    assert all(v["ok"] for v in w.verify().values())
    from world_build import validate as V
    issues = V.validate_snapshot(w, w.snapshot(write=False), check_assets=False)
    assert not [i for i in issues if i["rule"] == "border_clearance"], issues
    snap = w.snapshot(write=False)
    rows = [round(e["pos"][2], 1) for r in snap["regions"].values() for e in r["state"]["entities"].values()]
    assert len(rows) == len(set(rows)) == placed
