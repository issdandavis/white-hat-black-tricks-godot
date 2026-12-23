import json
import os

import pytest

from world_build import (World, NotLeaseHolder, LeaseConflict, SeamConflict, OpRejected, BadInput,
                         IntegrityError)
from world_build import diff as D
from conftest import place


def test_claim_op_release_cycle(world):
    world.claim("alice", "r0_0")
    r = world.submit("alice", place(10, 10, tags=["prop"]))
    assert r["region"] == "r0_0" and r["results"][0]["id"] == "e-r0_0-1" and r["seams"] == []
    st = world.region_state("r0_0")
    assert st["entities"]["e-r0_0-1"]["tags"] == ["prop"]
    assert world.release("alice", "r0_0") == ["region:r0_0"]
    with pytest.raises(NotLeaseHolder, match="not claimed"):
        world.submit("alice", place(5, 5))


def test_region_inferred_from_position_and_id(world):
    world.claim("a", "r1_1")
    r = world.submit("a", place(30, 30, id="crate1"))
    assert r["region"] == "r1_1"
    r = world.submit("a", {"type": "move", "id": "crate1", "rot_y": 450})
    assert r["region"] == "r1_1"
    assert world.region_state("r1_1")["entities"]["crate1"]["rot_y"] == 90


def test_other_agents_cannot_write_or_steal(world):
    world.claim("alice", "r0_0")
    with pytest.raises(LeaseConflict) as e:
        world.claim("bob", "r0_0")
    assert e.value.details["holder"] == "alice"
    with pytest.raises(NotLeaseHolder, match="held by alice"):
        world.submit("bob", place(5, 5))


def test_lease_expiry_and_takeover(world, tmp_path):
    clock = [1000.0]
    w = World(world.dir, now=lambda: clock[0])
    w.claim("alice", "r0_0", ttl=10)
    clock[0] += 11
    w.claim("bob", "r0_0", ttl=10)  # expired: takeover allowed
    with pytest.raises(NotLeaseHolder):
        w.submit("alice", place(5, 5))
    w.submit("bob", place(5, 5))


def test_heartbeat_extends_region_not_auto_seams(world):
    clock = [1000.0]
    w = World(world.dir, now=lambda: clock[0])
    w.claim("alice", "r0_0", ttl=10)
    w.submit("alice", place(19, 10))  # in the east seam band -> auto seam (seam_ttl 30, capped by lease = 10)
    clock[0] += 8
    hb = w.heartbeat("alice", ttl=100)
    assert [x["key"] for x in hb] == ["region:r0_0"]
    clock[0] += 5  # seam lapsed, region still live
    keys = {lz["key"]: lz["live"] for lz in w.leases.list()}
    assert keys["region:r0_0"] and not keys["seam:r0_0|r1_0"]


def test_bounds_collision_and_stacking(world):
    world.claim("a", "r0_0")
    with pytest.raises(OpRejected, match="outside region"):
        world.submit("a", place(19.8, 5), region="r0_0")
    world.submit("a", place(5, 5, id="base"))
    with pytest.raises(OpRejected, match="overlaps solid entity base"):
        world.submit("a", place(5.5, 5))
    world.submit("a", place(5.5, 5, id="on_top", solid=False))
    world.submit("a", {"type": "place", "asset": "props/crate.glb", "pos": [5, 1.0, 5], "id": "stacked"})
    assert set(world.region_state("r0_0")["entities"]) == {"base", "on_top", "stacked"}


def test_missing_asset_rejected(world):
    world.claim("a", "r0_0")
    with pytest.raises(OpRejected, match="not found"):
        world.submit("a", place(5, 5, asset="props/ghost.glb"))


def test_batch_is_all_or_nothing(world):
    world.claim("a", "r0_0")
    with pytest.raises(OpRejected, match="op 2"):
        world.submit("a", [place(2, 2), place(6, 6), place(2.2, 2.2)])
    assert world.records("r0_0") == []


def test_npc_budget(world):
    world.claim("a", "r0_0")
    world.submit("a", {"type": "spawn_npc", "archetype": "student.walker", "pos": [5, 5], "count": 3})
    with pytest.raises(OpRejected, match="budget is 4"):
        world.submit("a", {"type": "spawn_npc", "archetype": "student.walker", "pos": [6, 6], "count": 2})


def test_seam_lease_auto_and_conflict(world):
    world.claim("alice", "r0_0")
    world.claim("bob", "r1_0")
    r = world.submit("alice", place(18.5, 10))
    assert r["seams"] == ["seam:r0_0|r1_0"]
    with pytest.raises(SeamConflict) as e:
        world.submit("bob", place(21, 10))
    assert e.value.details["holder"] == "alice"
    world.submit("bob", place(30, 10))  # interior of r1_0 is fine
    world.release("alice", "r0_0", seams_only=True)
    world.submit("bob", place(21.5, 10))


def test_cross_border_clearance(world):
    world.claim("alice", "r0_0")
    world.claim("bob", "r1_0")
    world.submit("alice", place(19.4, 10))  # east edge at 19.9
    world.release("alice", seams_only=True)
    with pytest.raises(OpRejected, match="min clearance"):
        world.submit("bob", place(20.6, 10))  # west edge at 20.1 -> 0.2 m gap < 0.5
    world.submit("bob", place(21.0, 10))


def test_corner_takes_diagonal_seams(world):
    world.claim("a", "r0_0")
    r = world.submit("a", place(19, 19))
    assert r["seams"] == ["seam:r0_0|r0_1", "seam:r0_0|r1_0", "seam:r0_0|r1_1"]


def test_removing_from_seam_needs_seam(world):
    world.claim("alice", "r0_0")
    world.claim("bob", "r1_0")
    world.submit("alice", place(18.5, 10, id="edge"))
    world.release("alice", seams_only=True)
    world.submit("bob", place(21.5, 5))  # bob now holds the seam
    with pytest.raises(SeamConflict):
        world.submit("alice", {"type": "remove", "id": "edge"})


def test_idempotent_op_ids(world):
    world.claim("a", "r0_0")
    r1 = world.submit("a", place(5, 5, op_id="op-1"))
    r2 = world.submit("a", place(5, 5, op_id="op-1"))
    assert r2["results"][0]["duplicate"] and r2["results"][0]["seq"] == r1["results"][0]["seq"]
    assert len(world.records("r0_0")) == 1
    with pytest.raises(BadInput, match="twice"):
        world.submit("a", [place(1, 1, op_id="x"), place(3, 3, op_id="x")])


def test_rollback_snapshot_diff(world):
    world.claim("a", "r0_0")
    world.submit("a", place(2, 2, id="c1"))
    world.submit("a", place(6, 6, id="c2"))
    s1 = world.snapshot(name="s1")
    world.submit("a", {"type": "remove", "id": "c1"})
    world.submit("a", {"type": "move", "id": "c2", "pos": [8, 0, 8]})
    world.submit("a", place(12, 12, id="c3"))
    s2 = world.snapshot(name="s2")
    d = D.diff_snapshots(s1, s2)
    ent = d["regions"]["r0_0"]["entities"]
    assert ent["added"] == ["c3"] and ent["removed"] == ["c1"] and "pos" in ent["changed"]["c2"]
    assert "c3" in D.diff_markdown(d)
    world.rollback("a", "r0_0", 2)
    st = world.region_state("r0_0")
    assert set(st["entities"]) == {"c1", "c2"} and st["entities"]["c2"]["pos"] == [6, 0, 6]
    # history is kept: the rollback is itself an op, and can be rolled back
    assert world.records("r0_0")[-1]["type"] == "rollback"
    world.rollback("a", "r0_0", 5)
    assert set(world.region_state("r0_0")["entities"]) == {"c2", "c3"}
    assert D.diff_snapshots(s2, world.snapshot(write=False))["totals"] == {"added": 0, "removed": 0, "changed": 0}
    with pytest.raises(BadInput, match="lower than"):
        world.rollback("a", "r0_0", 99)
    with pytest.raises(BadInput, match="already exists"):
        world.snapshot(name="s1")


def test_rollback_needs_seams_for_border_changes(world):
    world.claim("alice", "r0_0")
    world.claim("bob", "r1_0")
    world.submit("alice", place(5, 5))
    world.submit("alice", place(18.5, 10))
    world.release("alice", seams_only=True)
    world.submit("bob", place(22, 3))
    with pytest.raises(SeamConflict):
        world.rollback("alice", "r0_0", 1)


def test_status(world):
    world.claim("alice", "r0_0")
    world.submit("alice", place(18.5, 10))
    s = world.status()
    assert s["regions"]["r0_0"]["holder"] == "alice" and s["regions"]["r0_0"]["entities"] == 1
    assert s["regions"]["r1_0"]["holder"] is None
    assert s["seams"][0]["seam"] == "r0_0|r1_0"


def test_tamper_and_torn_tail_detection(world):
    world.claim("a", "r0_0")
    world.submit("a", [place(2, 2), place(6, 6)])
    p = world.log_path("r0_0")
    lines = open(p).read().splitlines()
    rec = json.loads(lines[0])
    rec["args"]["pos"] = [3, 0, 3]
    open(p, "w").write(json.dumps(rec) + "\n" + lines[1] + "\n")
    v = World(world.dir).verify()
    assert not v["r0_0"]["ok"] and "hash" in v["r0_0"]["error"]
    # restore, then simulate a crash mid-write
    open(p, "w").write("\n".join(lines) + "\n")
    with open(p, "a") as f:
        f.write('{"v":1,"seq":3,"trunc')
    with pytest.raises(IntegrityError, match="torn"):
        world.submit("a", place(10, 10))
    assert len(world.neighbor_state("r0_0")["entities"]) == 2  # lock-free readers tolerate it
    bak = world.repair("r0_0")
    assert bak and os.path.exists(bak)
    world.submit("a", place(10, 10))
    assert World(world.dir).verify()["r0_0"]["head_seq"] == 3


def test_seam_claim_requires_neighbor_and_region(world):
    with pytest.raises(BadInput, match="not neighbours"):
        world.claim_seam("a", "r0_0", "r2_0")
    with pytest.raises(NotLeaseHolder):
        world.claim_seam("a", "r0_0", "r1_0")
    world.claim("a", "r0_0")
    assert world.claim_seam("a", "r0_0", "r1_0")["key"] == "seam:r0_0|r1_0"
