"""Gossip pass (full mode): shareable facts spread through chat with told_by / origin / hops / confidence.
All facts here are original test fixtures or the toolkit's own WHBT example definitions."""
import copy
import hashlib
import json

import pytest

from agentic_npc import NpcBrain, World, load_definitions, simulate
from agentic_npc import gossip
from agentic_npc.memory import LongTermMemory
from conftest import EXAMPLES


def _hash(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def _brain(defs, world, npc_id, seed=7):
    d = next(x for x in defs if x["id"] == npc_id)
    b = NpcBrain(copy.deepcopy(d), world, seed=seed, mode="full")
    b.names = {x["id"]: x["identity"]["display_name"] for x in defs}
    return b


def _tell(speaker, listener, tick):
    """One chat: speaker starts a chat with listener, the message is delivered, listener perceives it next tick."""
    speaker.partner = listener.id
    speaker.step_ticks = 0
    speaker._chat_tick(tick)
    for m in speaker.outbox:
        listener.inbox.append(m)
    speaker.outbox = []
    ev = []
    E = lambda typ, **kw: ev.append({"type": typ, **kw})  # noqa: E731
    listener._perceive(tick + 1, 1, 360, {}, [], E, {})
    return [e for e in ev if e["type"] == "gossip"]


def _only(brain, key, **fields):
    """Make `key` the brain's only memory (fixture fact), with optional gossip fields."""
    f = {"key": key, "text": f"fixture fact {key}", "importance": 0.6, "strength": 1.0, "count": 1,
         "need_hint": None, "first_tick": 0, "last_tick": 0, "seeded": True, "shareable": True}
    f.update(fields)
    brain.ltm.facts = {key: f}


# ------------------------------------------------------------------ unit: packet rules
def test_defaults_for_old_memories():
    old = {"key": "k", "text": "t", "importance": 0.5}
    assert gossip.hops_of(old) == 0 and gossip.confidence_of(old) == 1.0
    assert gossip.origin_of(old, "ana") == "ana" and gossip.shareable(old)
    p = gossip.make_packet(old, "ana")
    assert (p["told_by"], p["origin"], p["hops"], p["confidence"]) == ("ana", "ana", 1, gossip.GOSSIP_FADE)


def test_private_fact_is_never_a_candidate():
    facts = {"secret": {"key": "secret", "shareable": False}, "open": {"key": "open"}}
    assert [f["key"] for f in gossip.candidates(facts)] == ["open"]
    for tick in range(200):
        assert gossip.pick_fact({"secret": facts["secret"]}, 1, "a", "b", tick) is None


def test_listener_refuses_private_packet_and_keeps_stronger_copy():
    ltm = LongTermMemory(10, 0.0)
    bad = {"key": "s", "text": "x", "importance": 0.5, "shareable": False, "told_by": "a", "origin": "a", "hops": 1, "confidence": 0.6}
    assert not gossip.valid_packet(bad)
    ltm.seed("k", "mine", 0.5)
    p = dict(bad, key="k", shareable=True)
    assert ltm.learn_gossip(p, 1)[0] == "known"          # first-hand copy (confidence 1.0) is stronger
    assert "told_by" not in ltm.facts["k"]
    ltm.seed("priv", "mine", 0.5, shareable=False)
    assert ltm.learn_gossip(dict(p, key="priv", confidence=1.0), 1)[0] == "private"


# ------------------------------------------------------------------ chain A -> B -> C
def test_chain_hops_fade_told_by_origin(defs, world):
    a, b, c = (_brain(defs, world, n) for n in ("mara", "theo", "ines"))
    a.id, b.id, c.id = "ana", "ben", "cy"
    _only(a, "alley_mural")
    b.ltm.facts, c.ltm.facts = {}, {}
    [g1] = _tell(a, b, 10)
    assert (g1["told_by"], g1["origin"], g1["hops"]) == ("ana", "ana", 1)
    assert g1["confidence"] == pytest.approx(gossip.GOSSIP_FADE)
    b.ltm.facts = {"alley_mural": b.ltm.facts["alley_mural"]}   # retell only the heard rumor
    [g2] = _tell(b, c, 20)
    assert (g2["told_by"], g2["origin"], g2["hops"]) == ("ben", "ana", 2)
    assert g2["confidence"] == pytest.approx(gossip.GOSSIP_FADE ** 2)
    fb, fc = b.ltm.facts["alley_mural"], c.ltm.facts["alley_mural"]
    assert fb["heard"] and fc["heard"] and fb["told_by"] == "ana" and fc["told_by"] == "ben"


def test_fact_stops_at_max_hops_or_fade_floor(defs, world):
    a, b = _brain(defs, world, "mara"), _brain(defs, world, "theo")
    a.id, b.id = "ana", "ben"
    # held at max hops: not retold
    _only(a, "old_rumor", hops=gossip.GOSSIP_MAX_HOPS, confidence=1.0, told_by="zed", origin="zed")
    b.ltm.facts = {}
    assert _tell(a, b, 5) == [] and "old_rumor" not in b.ltm.facts
    # next copy would fall below the fade floor: not retold
    weak = gossip.GOSSIP_FADE_FLOOR / gossip.GOSSIP_FADE * 0.99
    _only(a, "faint_rumor", hops=1, confidence=weak, told_by="zed", origin="zed")
    assert _tell(a, b, 6) == [] and "faint_rumor" not in b.ltm.facts
    # just above: still travels
    _only(a, "ok_rumor", hops=1, confidence=gossip.GOSSIP_FADE_FLOOR / gossip.GOSSIP_FADE * 1.01, told_by="zed", origin="zed")
    [g] = _tell(a, b, 7)
    assert g["hops"] == 2 and g["origin"] == "zed" and g["told_by"] == "ana"


def test_long_chain_stops(defs, world):
    """Pass a fixture rumor down a line of holders; hops never exceed the max and confidence never drops below the floor."""
    ids = ["mara", "theo", "ines"]
    chain = [_brain(defs, world, ids[i % 3]) for i in range(6)]
    for i, br in enumerate(chain):
        br.id = f"n{i}"
        br.ltm.facts = {}
    _only(chain[0], "pier_lights")
    seen = []
    for i in range(len(chain) - 1):
        chain[i].ltm.facts = {k: v for k, v in chain[i].ltm.facts.items() if k == "pier_lights"}
        for g in _tell(chain[i], chain[i + 1], 10 * i):
            seen.append(g)
    assert [g["hops"] for g in seen] == [1, 2, 3]
    assert all(g["confidence"] >= gossip.GOSSIP_FADE_FLOOR for g in seen)
    assert all(g["origin"] == "n0" for g in seen)
    assert "pier_lights" not in chain[4].ltm.facts


def test_one_fact_per_chat_and_not_echoed_back(defs, world):
    a, b = _brain(defs, world, "theo"), _brain(defs, world, "mara")
    a.partner = b.id
    a.step_ticks = 0
    a._chat_tick(3)
    a.step_ticks = 1
    a._chat_tick(4)
    assert "fact" in a.outbox[0] and "fact" not in a.outbox[1]
    heard = {"key": "x", "told_by": "mara"}
    assert gossip.candidates({"x": heard}, listener="mara") == []
    assert gossip.candidates({"x": heard}, listener="ines") == [heard]


# ------------------------------------------------------------------ simulation level
def _private_keys(defs):
    return {(d["id"], k["key"]) for d in defs for k in d["knowledge"] if not k.get("shareable", True)}


def test_private_grandpa_bus_never_spreads(defs, world):
    assert ("mara", "grandpa_bus") in _private_keys(defs)
    chats = gossip_events = 0
    for seed in range(12):
        log = simulate(defs, world, ticks=576, seed=seed)       # 4 game days each
        chats += sum(e["type"] == "chat" for e in log["events"])
        gossip_events += sum(e["type"] == "gossip" for e in log["events"])
        for e in log["events"]:
            if e["type"] == "gossip":
                assert e["key"] != "grandpa_bus"
        for npc, snap in log["final"].items():
            keys = {m["key"] for m in snap["top_memories"]} | {m["key"] for m in snap.get("heard", [])}
            if npc != "mara":
                assert "grandpa_bus" not in keys
            for m in snap.get("heard", []):
                assert m["key"] != "grandpa_bus"
    assert chats > 20 and gossip_events > 20      # gossip really happened, just never the private fact


def test_private_fact_never_in_any_ltm(defs, world):
    """Stronger check than the snapshot: inspect every brain's full long-term memory after the run."""
    import agentic_npc.sim as simmod
    seen = {}
    orig = NpcBrain.snapshot

    def spy(self):
        seen[self.id] = set(self.ltm.facts)
        return orig(self)
    NpcBrain.snapshot = spy
    try:
        for seed in (3, 7, 11):
            simulate(defs, world, ticks=576, seed=seed)
            for npc, keys in seen.items():
                if npc != "mara":
                    assert "grandpa_bus" not in keys
    finally:
        NpcBrain.snapshot = orig
    assert simmod is not None


def test_fixed_seed_identical_runs(defs, world):
    for seed in (7, 11):
        a = simulate(defs, world, ticks=576, seed=seed)
        b = simulate(defs, world, ticks=576, seed=seed)
        assert _hash(a) == _hash(b)
        assert any(e["type"] == "gossip" for e in a["events"])
    assert _hash(simulate(defs, world, ticks=576, seed=7)) != _hash(simulate(defs, world, ticks=576, seed=8))


def test_core_mode_unchanged_by_gossip(defs, world):
    a = simulate(defs, world, ticks=288, seed=7, mode="core")
    b = simulate(defs, world, ticks=288, seed=7, mode="core", gossip_enabled=False)
    assert _hash(a) == _hash(b)
    assert not any(e["type"] == "gossip" for e in a["events"])


def test_never_follow_jules_still_holds_with_gossip(defs, world):
    from agentic_npc.definition import follow_player_issues
    for d in defs:
        assert follow_player_issues(d) == []
    for seed in (7, 11):
        log = simulate(defs, world, ticks=576, seed=seed, record_intents=True)
        assert any(e["type"] == "gossip" for e in log["events"])
        for i in log["intents"]:
            it = i["intent"]
            assert it["type"] in {"go_to", "talk_to", "play", "idle"}
            assert "jules" not in json.dumps(it).lower() and "player" not in json.dumps(it).lower()
        for e in log["events"]:
            if e["type"] == "gossip":   # gossip is memory only; it never becomes a target
                assert e["told_by"] not in ("jules", "player")
