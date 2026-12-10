"""Automated tests for Hollis* (tide keeper): headless, seeded, through the AgentBridge (adapter or real).

Run:   python3 -m pytest -q studio/handoff/gamer-grok/hollis/tests            (from the game root; ~1 min)
       HOLLIS_SEEDS=7 python3 -m pytest -q ...                                 (one seed, ~25 s)
       HOLLIS_GODOT=1 python3 -m pytest -q ...                                 (adds the headless-Godot parity run)
       HOLLIS_BRIDGE_PORT=8765 python3 -m pytest -q ... -k live               (talk to the REAL AgentBridge once Hollis is wired in)

Needs /workspace/shared-tools/character_harness (and the NPC kit it wraps). Stdlib + pytest only. Never edits godot_slice.
"""
import json
import os
import re
import sys
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
GAME = PKG.parents[3]
HARNESS = Path(os.environ.get("CHARACTER_HARNESS", "/workspace/shared-tools/character_harness"))
if not HARNESS.is_dir():
    pytest.skip(f"character_harness not found at {HARNESS}", allow_module_level=True)
sys.path.insert(0, str(HARNESS))

from charharness import build_context, load_package, run_python            # noqa: E402
from charharness import checks as C                                         # noqa: E402
from charharness.bridge import BridgeClient, BridgeError, InProcessTransport, SimAgentBridge, TcpTransport  # noqa: E402
from charharness.package import validate_package, has_errors                # noqa: E402
from charharness.suite import run_suite                                     # noqa: E402
from agentic_npc import timeutil                                            # noqa: E402

SEEDS = [int(s) for s in os.environ.get("HOLLIS_SEEDS", "1,7,42").split(",")]


@pytest.fixture(scope="module")
def ctx():
    return build_context(load_package(PKG))


@pytest.fixture(scope="module")
def timelines(ctx):
    return {(s, m): run_python(ctx, s, 7, "D1 06:00", m) for s in SEEDS for m in ("core", "full")}


def bad(checks):
    return [f"{c.name}: {c.detail}" for c in checks if not c.ok and not c.warn]


# ------------------------------------------------------------------ package
def test_package_validates_against_the_game():
    issues = validate_package(PKG, GAME)
    assert not has_errors(issues), [i.message for i in issues]


def test_name_is_fresh():
    names = {"jules", "mara", "theo", "ines", "izack"}
    pkg = load_package(PKG)
    assert pkg.id not in names and pkg.manifest["display_name"].lower().rstrip("*") not in names


def test_licence_log_and_original():
    m = json.loads((PKG / "character.json").read_text())
    assert m["license"] == "MIT" and m["original"] is True and m["assets"] == []
    assert "MIT" in (PKG / "LICENSES.md").read_text()


def test_overlay_places_match_game_spots():
    """Every overlay place that is an engine spot must sit exactly where town_data.gd SPOTS puts it, in the same district."""
    td = (GAME / "godot_slice" / "scripts" / "town_data.gd").read_text(encoding="utf-8")
    spots = dict((m.group(1), (float(m.group(2)), float(m.group(3)))) for m in re.finditer(r'"(\w+)": \[(-?[\d.]+), (-?[\d.]+), (?:true|false)', td))
    zones = re.findall(r'"#[0-9a-f]{6}", "(\w+)"', td)
    overlay = json.loads((PKG / "world" / "overlay.json").read_text())
    for p in overlay["places"]:
        assert p["id"] in spots, f"{p['id']} is not a SPOTS marker in town_data.gd"
        assert tuple(p["pos"]) == spots[p["id"]], f"{p['id']} {p['pos']} != {spots[p['id']]}"
        assert p["area"] in zones, p["area"]


def test_objects_are_wired_to_places_and_have_engine_names(ctx):
    for o in ctx.world.objects.values():
        assert o["place"] in ctx.world.places
        assert o.get("engine_object"), f"{o['id']} has no engine_object (Gamer Grok needs it to bind the prop)"


# ------------------------------------------------------------------ guardrail
def test_never_follows_jules_forged_inputs_rejected(ctx):
    assert not bad(C.check_forged(ctx))


@pytest.mark.parametrize("mode", ["core", "full"])
def test_no_player_targets_ever(ctx, timelines, mode):
    for s in SEEDS:
        c = C.check_no_player_targets(ctx, timelines[(s, mode)])
        assert c.ok, c.detail


def test_declared_guardrail_and_actions_have_no_player_affordance(ctx):
    d = ctx.primary
    assert d.get("guardrails", {}).get("never_seek_player", True) is True
    txt = json.dumps(d["actions"]).lower()
    assert "follow" not in txt and "player" not in txt and "jules" not in txt


# ------------------------------------------------------------------ routine, needs, objects (seeded, 7 days, both modes)
@pytest.mark.parametrize("mode", ["core", "full"])
def test_routine(ctx, timelines, mode):
    spec = ctx.pkg.spec
    for s in SEEDS:
        res = C.check_routine(ctx, spec, timelines[(s, mode)])
        assert res and not bad(res)


@pytest.mark.parametrize("mode", ["core", "full"])
def test_needs(ctx, timelines, mode):
    for s in SEEDS:
        res = C.check_needs(ctx, ctx.pkg.spec, timelines[(s, mode)])
        assert res and not bad(res)


@pytest.mark.parametrize("mode", ["core", "full"])
def test_smart_objects(ctx, timelines, mode):
    for s in SEEDS:
        res = C.check_objects(ctx, ctx.pkg.spec, timelines[(s, mode)])
        assert res and not bad(res)


def test_clock_is_wound_at_least_twice_a_weekday_and_never_over_cap(ctx, timelines):
    tl = timelines[(SEEDS[0], "core")]
    per = {}
    for e in tl.events:
        if e["type"] == "use_object" and e["object"] == "tide_clock":
            d = e["t"].split()[0]
            per[d] = per.get(d, 0) + 1
    assert per and max(per.values()) <= 6          # uses_per_day cap
    assert per.get("D2", 0) >= 2                   # D2 = Wednesday (D1 = Tuesday)


def test_weekday_morning_is_at_the_pier_weekend_at_the_ferry(ctx, timelines):
    tl = timelines[(SEEDS[0], "core")]
    seen = {}
    for r in tl.rows:
        if r["npc"] != "hollis" or not 8 * 60 <= r["minute"] <= 10 * 60 or r["day"] < 1:
            continue
        wd = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"][(r["day"] + 0) % 7]    # D1 = Tuesday
        seen.setdefault(wd, set()).add(r["location"])
    for wd in ("mon", "tue", "wed", "thu", "fri"):
        if wd in seen:
            assert "pier_end" in seen[wd], (wd, seen[wd])
    for wd in ("sat", "sun"):
        if wd in seen:
            assert "ferry_slip" in seen[wd], (wd, seen[wd])


def test_kayak_hut_is_only_visited_in_opening_hours(ctx, timelines):
    for s in SEEDS:
        for r in timelines[(s, "core")].rows:
            if r["npc"] == "hollis" and r["location"] == "kayak_hut" and r["doing"]:
                assert 9 * 60 <= r["minute"] < 19 * 60 + 10, (r["t"], r["doing"])


def test_world_enforces_hours_capacity_and_daily_cap(ctx):
    w = ctx.new_world()
    clock = w.objects["tide_clock"]
    assert clock["capacity"] == 1 and clock["uses_per_day"] == 6
    w.set_time(1)
    assert not w.object_free(clock, 3 * 60, "hollis")                    # closed before 05:30
    assert w.object_free(clock, 8 * 60, "hollis")
    assert w.claim("pier_end", "tide_clock_service", 8 * 60, "hollis")   # first claim ok
    assert not w.object_free(clock, 8 * 60, "someone_else")              # capacity 1: second user is refused
    w.release("tide_clock", "hollis")
    for _ in range(6):                                                   # burn the daily cap (one already used above)
        o = w.claim("pier_end", "tide_clock_service", 9 * 60, "hollis")
        if o:
            w.release("tide_clock", "hollis")
    assert w.claim("pier_end", "tide_clock_service", 9 * 60, "hollis") is None
    w.set_time(2)
    assert w.claim("pier_end", "tide_clock_service", 9 * 60, "hollis")   # new day, counter reset


def test_deterministic_and_seeds_differ(ctx):
    a = run_python(ctx, 7, 3, "D1 06:00", "full").digest()
    b = run_python(ctx, 7, 3, "D1 06:00", "full").digest()
    assert a == b
    assert len({run_python(ctx, s, 3, "D1 06:00", "full").digest() for s in (1, 7, 42)}) > 1


# ------------------------------------------------------------------ AgentBridge
@pytest.fixture
def bridge(ctx):
    return BridgeClient(InProcessTransport(SimAgentBridge(ctx, seed=7, start="D1 06:00")))


def test_bridge_keeper_is_on_the_pier_winding_the_clock(bridge):
    bridge.wait_until("D1 08:10")
    bridge.go_to("pier_end")
    o = bridge.observe()["obs"]
    assert any("Hollis" in n["name"] for n in o["nearby"] if n["kind"] == "person")
    x = o["x_npcs"][0]
    assert x["place"] == "pier_end" and x["object"] == "tide_clock"


def test_bridge_kayak_hut_open_afternoon_empty_at_night(bridge):
    bridge.wait_until("D1 14:00")
    bridge.go_to("kayak_hut")
    assert any("Hollis" in n["name"] for n in bridge.observe()["obs"]["nearby"])
    bridge.wait_until("D1 21:00")
    bridge.go_to("kayak_hut")
    assert not any("Hollis" in n["name"] for n in bridge.observe()["obs"]["nearby"] if n["kind"] == "person")


def test_bridge_asleep_at_midnight(bridge):
    bridge.wait_until("D1 23:50")
    bridge.go_to("home_b")
    x = bridge.observe()["obs"]["x_npcs"][0]
    assert x["place"] == "home_b" and x["doing"] == "sleep"


def test_bridge_talk_in_range_and_not_following(bridge):
    bridge.wait_until("D1 08:10")
    bridge.go_to("pier_end")
    r = bridge.talk("Hollis* (tide keeper)")
    assert r["result"]["line"]
    bridge.go_to("bus_stop") if "bus_stop" in [p["id"] for p in bridge.places()["result"]["places"]] else bridge.go_to("fish_bar")
    for _ in range(12):
        bridge.wait(10)
        x = bridge.observe()["obs"]["x_npcs"][0]
        assert x["place"] in ("pier_end", "ferry_slip", "home_b", "boardwalk_bench", "kayak_hut", "fish_bar"), x
    # the keeper stayed on his routine place while Jules stood somewhere else
    assert bridge.observe()["obs"]["x_npcs"][0]["place"] == "pier_end"


def test_bridge_independence_from_jules(ctx):
    from charharness.bridge_checks import independence_check
    c = independence_check(ctx, ctx.pkg.spec, SEEDS[0], "D1 06:00")
    assert c.ok, c.detail


def test_bridge_matches_offline_sim(ctx):
    from charharness.bridge_checks import check_bridge
    out = check_bridge(ctx, ctx.pkg.spec, SEEDS[0], "D1 06:00")
    assert out and not bad(out)


@pytest.mark.skipif(not os.environ.get("HOLLIS_BRIDGE_PORT"), reason="set HOLLIS_BRIDGE_PORT to probe a running game's AgentBridge")
def test_live_bridge_keeper_probes():
    """Against the REAL AgentBridge (no x_npcs there): Jules visits the pier at 08:10 on a weekday and finds Hollis."""
    c = BridgeClient(TcpTransport("127.0.0.1", int(os.environ["HOLLIS_BRIDGE_PORT"]), timeout=60))
    c.hello()
    c.reset(7)
    c.wait_until("D1 08:10")
    c.go_to("pier_end")
    assert any("Hollis" in (n["id"] + n["name"]) for n in c.observe()["obs"]["nearby"])


# ------------------------------------------------------------------ whole suite + godot
def test_full_harness_suite_passes():
    rep = run_suite(PKG, GAME, seeds=SEEDS[:1] if os.environ.get("HOLLIS_SEEDS") else None, godot=False)
    assert rep.ok, [c.name + ": " + c.detail for c in rep.failed]
    assert rep.counts()["checks"] >= 80


@pytest.mark.skipif(not os.environ.get("HOLLIS_GODOT"), reason="set HOLLIS_GODOT=1 to run the headless Godot parity (skips itself if Godot is busy)")
def test_godot_parity():
    rep = run_suite(PKG, GAME, seeds=[7], days=3, godot=True, bridge=False)
    assert rep.ok, [c.name + ": " + c.detail for c in rep.failed]
    g = [c for c in rep.checks if c.group == "godot" and "parity_with_python" in c.name]
    assert g or any("skipped" in c.detail for c in rep.checks if c.group == "godot")
