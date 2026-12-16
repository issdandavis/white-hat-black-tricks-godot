"""hbt-lan/1 shapes: ids, accept/replay, undo, rejects, export conversion; tables match world_build + the game."""
import copy
import json
import os
import sys

import pytest

from lan_multiplayer import proto as P

WB_ROOT = "/workspace/shared-tools/world_build"
PIECES_JSON = "/workspace/college-hacker-game/tools/player_build_godot/addon/player_build/pieces.json"


def req(bot, seq, action, **kw):
    return dict(kw, op_id=f"{bot}:{seq}", seq=seq, action=action, ts=1)


def test_names_and_ids():
    for ok in ("codet", "peyton", "graphy-2", "melon-diablo", "gamer-grok", "chief", "new-bot-1"):
        assert P.check_bot(ok) == ok
    for bad in ("", "Codet", "-x", "a" * 25, "a b", None, 3):
        with pytest.raises(ValueError):
            P.check_bot(bad)
    assert P.op_id("codet", 3) == "codet:3" and P.piece_id_for("codet", 3) == "codet-0003"
    assert P.entity_to_op_id("lb.lan-smoke.graphy-2-0012") == "graphy-2:12"
    assert P.entity_to_op_id("new-bot-1-0001") == "new-bot-1:1"
    with pytest.raises(ValueError):
        P.entity_to_op_id("lb.x.p0007")
    assert P.parse_hostport("127.0.0.1:7777") == ("127.0.0.1", 7777)
    assert P.parse_hostport("localhost:7778") == ("127.0.0.1", 7778)
    for bad in ("10.0.0.2:7777", "127.0.0.1", "127.0.0.1:x", "127.0.0.1:70000"):
        with pytest.raises(ValueError):
            P.parse_hostport(bad)
    assert P.zone_of([6, 0, 4]) == "r0_0" and P.zone_of([40, 0, 70]) == "r1_2" and P.zone_of([-1, 0, 0]) == ""
    assert P.check_zone("r1_0") == "r1_0" and P.check_zone("") == ""
    with pytest.raises(ValueError):
        P.check_zone("zone1")


def test_peer_state_shape():
    s = P.peer_state(7, "codet", (1.234, 0, 2), 450.0, "walk", True, "wall", "r0_0", 3, "headless-peer")
    assert s == {"peer_id": 7, "bot_name": "codet", "pos": [1.23, 0.0, 2.0], "rot_y": 90.0, "anim_state": "walk",
                 "build_mode": True, "held_piece": "wall", "zone": "r0_0", "seq": 3, "mode": "headless-peer"}
    with pytest.raises(ValueError):
        P.peer_state(1, "x", anim_state="dance")


def test_accept_place_assigns_server_seq_and_record():
    st = P.BuildState("smoke")
    op = st.accept(req("codet", 1, "place", piece="wall", pos=[6, 0, 4.1], rot_y=450), "codet")
    assert op["server_seq"] == 1 and op["piece_id"] == "codet-0001" and op["rot_y"] == 90.0
    assert op["zone"] == "r0_0" and op["session_id"] == "smoke" and op["scale"] == 1.0
    r = op["record"]
    assert r["id"] == "codet-0001" and r["by"] == "codet" and r["wb_asset"] == "builtin:build_wall"
    assert r["footprint"] == [3.6, 0.2] and r["height"] == 3.8 and r["op_id"] == "codet:1"
    prop = st.accept(req("peyton", 1, "place", piece="crate", pos=[20, 0, 20]), "peyton")
    assert prop["category"] == "props" and prop["record"]["wb_builtin"] == "builtin:crate"
    assert prop["server_seq"] == 2


def test_duplicate_op_id_is_idempotent():
    st = P.BuildState()
    a = st.accept(req("codet", 1, "place", piece="floor", pos=[2, 0, 2]), "codet")
    b = st.accept(req("codet", 1, "place", piece="floor", pos=[2, 0, 2]), "codet")
    assert a is b and st.server_seq == 1 and len(st.pieces) == 1
    assert st.apply(a) is False


@pytest.mark.parametrize("bad,code", [
    ({"op_id": "peyton:1", "action": "place", "piece": "wall", "pos": [0, 0, 0]}, "bad_request"),
    ({"op_id": "codet:x", "action": "place", "piece": "wall", "pos": [0, 0, 0]}, "bad_request"),
    ({"op_id": "codet:1", "action": "fly"}, "bad_request"),
    ({"op_id": "codet:1", "action": "place", "piece": "castle", "pos": [0, 0, 0]}, "unknown_piece"),
    ({"op_id": "codet:1", "action": "place", "piece": "wall", "pos": [0, 0]}, "bad_request"),
    ({"op_id": "codet:1", "action": "place", "piece": "wall", "pos": [0, float("nan"), 0]}, "bad_request"),
    ({"op_id": "codet:1", "action": "place", "piece": "wall", "pos": [0, 0, 0], "scale": 2}, "bad_request"),
    ({"op_id": "codet:1", "action": "place", "piece": "wall", "pos": [0, 0, 0], "piece_id": "x-0009"}, "bad_request"),
    ({"op_id": "codet:1", "action": "remove", "piece_id": "nope-0001"}, "no_such_piece"),
    ({"op_id": "codet:1", "action": "undo"}, "nothing_to_undo"),
])
def test_rejects(bad, code):
    st = P.BuildState()
    with pytest.raises(P.LanError) as e:
        st.accept(bad, "codet")
    assert e.value.code == code and e.value.code in P.REJECT_CODES
    assert st.server_seq == 0 and not st.ops


def test_overlap_owner_and_zones():
    st = P.BuildState(enforce_zones=True)
    st.accept(req("codet", 1, "place", piece="wall", pos=[6, 0, 4.1], rot_y=90), "codet", "r0_0")
    with pytest.raises(P.LanError) as e:
        st.accept(req("peyton", 1, "place", piece="wall", pos=[6, 0, 4.1], rot_y=90), "peyton")
    assert e.value.code == "blocked"
    with pytest.raises(P.LanError) as e:
        st.accept(req("peyton", 2, "remove", piece_id="codet-0001"), "peyton")
    assert e.value.code == "not_owner"
    with pytest.raises(P.LanError) as e:
        st.accept(req("codet", 2, "place", piece="floor", pos=[40, 0, 2]), "codet", "r0_0")
    assert e.value.code == "zone_violation"
    st.accept(req("codet", 3, "place", piece="floor", pos=[40, 0, 2]), "codet", "")  # no zone hint -> free
    ob = P.BuildState(open_build=True)
    ob.accept(req("codet", 1, "place", piece="wall", pos=[6, 0, 4.1]), "codet")
    assert ob.accept(req("peyton", 1, "remove", piece_id="codet-0001"), "peyton")["action"] == "remove"


def test_undo_place_remove_restore_and_stale_entries():
    st = P.BuildState()
    st.accept(req("codet", 1, "place", piece="wall", pos=[6, 0, 4.1]), "codet")
    st.accept(req("codet", 2, "place", piece="floor", pos=[14, 0, 14]), "codet")
    rm = st.accept(req("codet", 3, "remove", piece_id="codet-0001"), "codet")
    u1 = st.accept(req("codet", 4, "undo"), "codet")
    assert u1["effect"] == "restore" and u1["undoes"] == rm["op_id"] and "codet-0001" in st.pieces
    assert st.pieces["codet-0001"]["server_seq"] == 1  # restored with its original record
    u2 = st.accept(req("codet", 5, "undo"), "codet")
    assert u2["effect"] == "remove" and u2["undoes"] == "codet:2" and "codet-0002" not in st.pieces
    # someone (open build) removes the wall: codet's stale place entry is skipped
    st.open_build = True
    st.accept(req("peyton", 1, "remove", piece_id="codet-0001"), "peyton")
    with pytest.raises(P.LanError) as e:
        st.accept(req("codet", 6, "undo"), "codet")
    assert e.value.code == "nothing_to_undo"


def test_replay_is_deterministic_and_idempotent():
    st = P.BuildState("s")
    st.accept(req("codet", 1, "place", piece="wall", pos=[6, 0, 4.1]), "codet")
    st.accept(req("peyton", 1, "place", piece="floor", pos=[14, 0, 14]), "peyton")
    st.accept(req("codet", 2, "remove", piece_id="codet-0001"), "codet")
    st.accept(req("codet", 3, "undo"), "codet")
    st.accept(req("peyton", 2, "place", piece="ramp", pos=[22, 0, 22]), "peyton")
    st.accept(req("peyton", 3, "undo"), "peyton")
    ops = copy.deepcopy(st.ops)
    shuffled = list(reversed(ops)) + ops[:3]  # out of order + repeats
    r = P.BuildState.replay(shuffled, "s")
    assert {k: v for k, v in r.pieces.items()} == st.pieces
    assert P.ops_digest(r.ops) == P.ops_digest(st.ops)
    assert [p["id"] for p in r.piece_list()] == ["codet-0001", "peyton-0001"]
    assert P.ops_digest(st.ops) != P.ops_digest(st.ops[:-1])


def test_tables_match_world_build_and_game():
    sys.path.insert(0, WB_ROOT)
    from world_build import model as M
    for k, v in P.STRUCTURES.items():
        spec = M.STRUCTURE_PIECES[v["wb_asset"]]
        assert spec["footprint"] == v["footprint"] and spec["height"] == v["height"], k
    for k, v in P.PROPS.items():
        assert v["wb_builtin"] in M.BUILTIN_ASSETS
    if os.path.isfile(PIECES_JSON):
        with open(PIECES_JSON) as f:
            text = f.read()
        for k in P.STRUCTURES:
            assert f'"{k}"' in text, f"{k} missing from the game's pieces.json"


def test_session_to_live_is_valid_player_build_live():
    sys.path.insert(0, WB_ROOT)
    from world_build import live_import as LI
    st = P.BuildState("smoke")
    st.accept(req("codet", 1, "place", piece="wall", pos=[6, 0, 4.1], rot_y=90), "codet")
    st.accept(req("graphy-2", 1, "place", piece="bench", pos=[20, 0, 6]), "graphy-2")
    sess = st.to_session(host="host", peers=["codet", "graphy-2", "host"])
    live = P.session_to_live(json.loads(json.dumps(sess)))
    parsed = LI.parse_live(live)
    assert parsed["build_id"] == "lan-smoke" and parsed["build_tag"] == P.tag_safe_build("smoke")
    assert [p["by"] for p in parsed["pieces"]] == ["codet", "graphy-2"]
    assert live["pieces"][0]["op_id"] == "codet:1" and live["lan"]["ops_digest"] == P.ops_digest(st.ops)
    assert LI.tag_safe("lan-" + "abcdefghijklmnop") == P.tag_safe_build("abcdefghijklmnop")
    bad = dict(sess, pieces=sess["pieces"][:1])
    with pytest.raises(ValueError):
        P.session_to_live(bad)
    with pytest.raises(ValueError):
        P.load_session({"schema": "nope"})


def test_save_json_atomic(tmp_path):
    p = tmp_path / "a" / "b.json"
    P.save_json(str(p), {"x": 1})
    assert json.loads(p.read_text()) == {"x": 1}
    assert [f.name for f in p.parent.iterdir()] == ["b.json"]


def test_client_hello_retries_while_bridge_busy():
    import json as _j, socket as _s, threading
    from lan_multiplayer.client import BridgeClient
    srv = _s.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(4)
    port = srv.getsockname()[1]
    def serve():
        for i in range(3):
            c, _ = srv.accept()
            f = c.makefile("rb")
            req = _j.loads(f.readline())
            rep = {"id": req["id"], "ok": i == 2}
            if i < 2:
                rep["error"] = {"code": "busy", "message": "one client at a time"}
            else:
                rep["result"] = {"protocol": "wbt-agent/1"}
            c.sendall((_j.dumps(rep) + "\n").encode()); f.close(); c.close()
    t = threading.Thread(target=serve, daemon=True); t.start()
    c = BridgeClient(port, timeout=3).connect()
    assert c.hello(wait=5)["result"]["protocol"] == "wbt-agent/1"
    c.close(); srv.close()
