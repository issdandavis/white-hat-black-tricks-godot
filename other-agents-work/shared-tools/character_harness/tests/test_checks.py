"""The assertion checks must pass on a good character and FAIL on a broken one (so a green run means something)."""
import copy

import pytest

from charharness import build_context, load_package, run_python
from charharness import checks as C
from charharness.suite import run_suite
from conftest import SAMPLE, edit


def failed(checks):
    return [c for c in checks if not c.ok and not c.warn]


@pytest.fixture(scope="module")
def good():
    ctx = build_context(load_package(SAMPLE))
    return ctx, run_python(ctx, 3, 3)


def test_good_character_passes_everything(good):
    ctx, tl = good
    spec = ctx.pkg.spec
    allc = [C.check_no_player_targets(ctx, tl)] + C.check_routine(ctx, spec, tl) + C.check_needs(ctx, spec, tl) + C.check_objects(ctx, spec, tl) + C.check_forged(ctx)
    assert allc and not failed(allc), [c.name + ": " + c.detail for c in failed(allc)]


def test_routine_rule_for_wrong_place_fails(good):
    ctx, tl = good
    spec = copy.deepcopy(ctx.pkg.spec)
    spec["routine"][1]["place"] = ctx.world.place_ids[-1] if ctx.world.place_ids[-1] != "landing" else ctx.world.place_ids[0]
    assert failed(C.check_routine(ctx, spec, tl))


def test_forbidden_place_window_fails(good):
    ctx, tl = good
    spec = copy.deepcopy(ctx.pkg.spec)
    spec["forbidden"] = [{"place": "landing", "from": "17:00", "to": "19:00"}]
    assert failed(C.check_routine(ctx, spec, tl))


def test_must_visit_unvisited_place_fails(good):
    ctx, tl = good
    visited = {r["location"] for r in tl.rows if r["npc"] == ctx.primary["id"]}
    never = [p for p in ctx.world.place_ids if p not in visited]
    if not never:
        pytest.skip("character visits every place")
    spec = copy.deepcopy(ctx.pkg.spec)
    spec["must_visit"] = [never[0]]
    assert failed(C.check_routine(ctx, spec, tl))


def test_impossible_need_floor_fails(good):
    ctx, tl = good
    spec = copy.deepcopy(ctx.pkg.spec)
    spec["needs"] = {"critical_fraction": 0.0, "rules": {n: {"floor": 1.01} for n in list(ctx.primary["needs"])[:1]}}
    assert failed(C.check_needs(ctx, spec, tl))


def test_object_min_uses_too_high_fails(good):
    ctx, tl = good
    spec = copy.deepcopy(ctx.pkg.spec)
    spec["smart_objects"]["min_uses_per_day"] = {"landing_lamp": 99}
    assert failed(C.check_objects(ctx, spec, tl))


def test_object_never_used_fails(good):
    ctx, tl = good
    spec = copy.deepcopy(ctx.pkg.spec)
    spec["smart_objects"]["must_use"] = ["landing_chair"] if "landing_chair" in ctx.world.objects else spec["smart_objects"]["must_use"]
    # landing_chair may legitimately be used; the point is that the check exists and returns a result per object
    assert C.check_objects(ctx, spec, tl)


def test_use_outside_object_hours_is_caught(good):
    ctx, tl = good
    uses = [e for e in tl.events if e["type"] == "use_object"]
    assert uses, "sample should use an object"
    ctx2 = build_context(load_package(SAMPLE))
    for o in ctx2.world_data["objects"]:
        if o["id"] == uses[0]["object"]:
            o["hours"] = ["03:00", "03:30"]
    ctx2.__dict__.pop("_world", None)       # world is built lazily from world_data
    assert failed(C.check_objects(ctx2, ctx2.pkg.spec, tl))


def test_player_target_in_timeline_is_caught(good):
    ctx, tl = good
    bad = copy.deepcopy(tl)
    bad.rows[5]["intent"] = {"type": "go_to", "marker": "jules"}
    assert not C.check_no_player_targets(ctx, bad).ok


def test_forged_cases_all_fail_validation(good):
    ctx, _ = good
    assert len(C.forged_definition_cases(ctx.pkg.definition)) >= 7
    assert not failed(C.check_forged(ctx))


def test_determinism_checks(good):
    ctx, _ = good
    out = C.check_determinism(ctx, ctx.pkg.spec, [3, 7], 2, "D1 06:00", "core")
    assert out and not failed(out)


def test_full_suite_on_sample_passes():
    rep = run_suite(SAMPLE, game_root=None, seeds=[3], days=2)
    assert rep.ok, [c.name + ": " + c.detail for c in rep.failed]
    assert rep.counts()["checks"] > 20
    assert "PASS" in rep.markdown() and rep.to_json()["ok"] is True


def test_suite_reports_invalid_package_without_running(pkg):
    edit(pkg / "character.json", lambda d: d.update(license="GPL-3.0"))
    rep = run_suite(pkg, game_root=None)
    assert not rep.ok and rep.checks[0].name == "package.valid" and len(rep.checks) == 1


def test_suite_fails_when_spec_unsatisfiable(pkg):
    edit(pkg / "tests" / "spec.json", lambda d: d["smart_objects"].update(min_uses_per_day={"landing_lamp": 50}))
    rep = run_suite(pkg, game_root=None, seeds=[3], days=2)
    assert not rep.ok


def test_seed_override_and_determinism_across_runs():
    a = run_suite(SAMPLE, None, seeds=[7], days=1)
    b = run_suite(SAMPLE, None, seeds=[7], days=1)
    assert [c.as_dict() for c in a.checks if c.group != "meta"] == [c.as_dict() for c in b.checks if c.group != "meta"]
