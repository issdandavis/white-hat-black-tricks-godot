import pytest

from world_build import BadInput, init_world
from world_build import ops as O
from conftest import place


@pytest.mark.parametrize("op,msg", [
    ({"type": "teleport"}, "unknown op type"),
    ({"type": "place", "asset": "/etc/passwd.glb", "pos": [1, 0, 1]}, "relative"),
    ({"type": "place", "asset": "../x.glb", "pos": [1, 0, 1]}, "'..'"),
    ({"type": "place", "asset": "props/a.png", "pos": [1, 0, 1]}, "extension"),
    ({"type": "place", "asset": "builtin:dragon", "pos": [1, 0, 1]}, "unknown builtin"),
    ({"type": "place", "asset": "props/crate.glb", "pos": [1, "x", 1]}, "finite number"),
    ({"type": "place", "asset": "props/crate.glb", "pos": [1, 0, 1], "scale": 0}, "scale"),
    ({"type": "place", "asset": "props/crate.glb", "pos": [1, 0, 1], "tags": ["Bad Tag"]}, "bad tag"),
    ({"type": "place", "asset": "props/crate.glb", "pos": [1, 0, 1], "colour": "red"}, "unknown field"),
    ({"type": "place", "asset": "props/crate.glb", "pos": [1, 0, 1], "id": "has space"}, "bad id"),
    ({"type": "move", "id": "e1"}, "pos and/or rot_y"),
    ({"type": "paint_zone", "zone": "lava", "rect": [0, 0, 1, 1]}, "unknown zone"),
    ({"type": "paint_zone", "zone": "grass", "rect": [2, 0, 1, 1]}, "x1 > x0"),
    ({"type": "add_path", "points": [[0, 0]]}, "at least 2"),
    ({"type": "add_path", "points": [[0, 0], [0, 0]]}, "same point"),
    ({"type": "add_path", "points": [[0, 0], [1, 1]], "kind": "teleporter"}, "unknown path kind"),
    ({"type": "spawn_npc", "archetype": "bad archetype!", "pos": [1, 1]}, "archetype"),
    ({"type": "spawn_npc", "archetype": "a", "pos": [1, 1], "count": 0}, "count"),
    ({"type": "rollback", "to_seq": -1}, "to_seq"),
])
def test_bad_ops_are_rejected_with_clear_errors(world, op, msg):
    with pytest.raises(BadInput) as e:
        O.normalize_op(world.cfg, op)
    assert msg in e.value.message


def test_bad_agent_and_region(world):
    with pytest.raises(BadInput, match="agent"):
        world.claim("", "r0_0")
    with pytest.raises(BadInput, match="outside"):
        world.claim("a", "r9_9")
    with pytest.raises(BadInput, match="bad region id"):
        world.claim("a", "north")


def test_out_of_world_position(world):
    world.claim("a", "r0_0")
    with pytest.raises(BadInput, match="outside the world"):
        world.submit("a", place(-5, 5))


def test_empty_and_oversized_batches(world):
    with pytest.raises(BadInput):
        world.submit("a", [])
    with pytest.raises(BadInput, match="at most"):
        world.submit("a", [place(1, 1)] * 501)


def test_init_validation(tmp_path):
    with pytest.raises(BadInput):
        init_world(str(tmp_path / "x"), cols=0)
    with pytest.raises(BadInput, match="asset_root"):
        init_world(str(tmp_path / "y"), asset_root=str(tmp_path / "nope"))
    init_world(str(tmp_path / "z"))
    with pytest.raises(BadInput, match="already exists"):
        init_world(str(tmp_path / "z"))
