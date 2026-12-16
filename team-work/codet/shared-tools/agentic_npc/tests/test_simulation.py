import json
import re

import pytest

from conftest import EXAMPLES, TOOL
from agentic_npc import LLMBackend, TemplateBackend, load_definitions, simulate
from agentic_npc.dialogue import LineRequest, build_prompt, sanitize
from agentic_npc.report import day_in_the_life


def canon(log):
    return json.dumps(log, sort_keys=True)


def decisions(log, npc=None):
    return [(e["tick"], e["npc"], e["goal"], json.dumps(e["plan"])) for e in log["events"]
            if e["type"] == "decide" and (npc is None or e["npc"] == npc)]


def test_simulation_is_deterministic(defs, world):
    a = simulate(defs, world, ticks=288, seed=11)
    b = simulate(defs, world, ticks=288, seed=11)
    assert canon(a) == canon(b)
    c = simulate(defs, world, ticks=288, seed=12)
    assert canon(a) != canon(c)


def test_determinism_survives_input_order(defs, world):
    a = simulate(defs, world, ticks=144, seed=5)
    b = simulate(list(reversed(defs)), world, ticks=144, seed=5)
    assert canon(a) == canon(b)


def test_core_mode_npcs_are_independent(defs, world):
    """Core mode (what the Godot addon runs) must not depend on who else is simulated."""
    together = simulate(defs, world, ticks=288, seed=7, mode="core")
    mara = [d for d in defs if d["id"] == "mara"]
    alone = simulate(mara, world, ticks=288, seed=7, mode="core")
    assert decisions(together, "mara") == decisions(alone, "mara")


def test_log_shape_and_guardrail(defs, world):
    log = simulate(defs, world, ticks=144, seed=7)
    assert log["format"] == "agentic_npc.log/1"
    assert log["meta"]["end"] == "D2 06:00"
    types = {e["type"] for e in log["events"]}
    assert {"decide", "act", "act_end", "move", "arrive", "say", "perceive", "remember", "reflect"} <= types
    for e in log["events"]:
        for k in ("place", "to"):
            if k in e:
                assert e[k] in world.places, e            # never 'player' or anything off-map
        if e["type"] == "decide":
            assert all(s["place"] in world.places for s in e["plan"])
            assert e["candidates"][0]["total"] >= e["candidates"][-1]["total"]
    # the player is perceived (scripted world events) but never targeted
    assert any(e["type"] == "perceive" and "player_present" in e["what"] for e in log["events"])


def test_the_day_looks_like_the_docs(defs, world):
    log = simulate(defs, world, ticks=144, seed=7)
    acts = [(e["npc"], e["action"], e["place"]) for e in log["events"] if e["type"] == "act"]
    assert ("mara", "work_shift", "cafe_counter") in acts
    assert ("mara", "wait_for_bus", "bus_stop") in acts
    assert ("ines", "work_shift", "library_desk") in acts
    assert ("theo", "perform", "landing") in acts
    sleeps = {n for n, a, p in acts if a == "sleep"}
    assert sleeps == {"mara", "theo", "ines"}
    for n, a, p in acts:
        if a == "sleep":
            assert p == {"mara": "mara_home", "theo": "apt_3a", "ines": "home_a"}[n]
    said = [e["text"] for e in log["events"] if e["type"] == "say"]
    assert "Closers ride the last bus. Every night. Count us." in said
    assert not any("{" in s for s in said)


def test_full_mode_memory_and_relationships(defs, world):
    log = simulate(defs, world, ticks=144, seed=7)
    theo = log["final"]["theo"]
    start = log["npcs"]["theo"]["start"]["relationships"]["mara"]["familiarity"]
    assert theo["relationships"]["mara"]["familiarity"] > start
    assert any(m["key"].startswith(("saw:", "event:", "chat:")) for m in theo["top_memories"])


def test_dialogue_backend_never_changes_behavior(defs, world):
    calls = []

    def fake_llm(prompt):
        calls.append(prompt)
        return '"By the gods, another latte!"  \nsecond line ignored'

    base = simulate(defs, world, ticks=144, seed=9)
    llm = simulate(defs, world, ticks=144, seed=9, dialogue=LLMBackend(fake_llm))
    assert decisions(base) == decisions(llm)
    assert calls and llm["meta"]["dialogue_backend"] == "llm"
    texts = [e for e in llm["events"] if e["type"] == "say" and e["source"] == "llm"]
    assert texts and texts[0]["text"] == "By the gods, another latte!"

    def broken(prompt):
        raise TimeoutError("model offline")
    fb = simulate(defs, world, ticks=144, seed=9, dialogue=LLMBackend(broken))
    assert decisions(fb) == decisions(base)
    assert all(e["source"] in ("template_fallback", "schedule") for e in fb["events"] if e["type"] == "say")


def test_prompt_and_sanitize(defs):
    mara = next(d for d in defs if d["id"] == "mara")
    p = build_prompt(LineRequest(mara, "work_shift", {"name": "Mara", "place": "the counter", "time": "08:00"}, ["Count us."]))
    assert "never ask the player to follow you" in p and "PG-13" in p and "Mara" in p
    assert sanitize("You loser.", mara) is None                       # taboo
    assert sanitize("Closers ride.", mara) == "Closers ride."         # whole-word taboo only
    long = " ".join(["word"] * 80)
    assert sanitize(long, mara).endswith("...") and len(sanitize(long, mara).split()) == mara["dialogue"]["style"]["max_words"]
    assert sanitize("", mara) is None and sanitize(None, mara) is None


def test_no_provider_keys_in_source():
    src = "\n".join(p.read_text() for p in (TOOL / "agentic_npc").rglob("*.py"))
    assert not re.search(r"(api[_-]?key|OPENAI|ANTHROPIC|XAI_|sk-[A-Za-z0-9]{8})", src, re.I)


def test_markdown_summary(defs, world):
    md = day_in_the_life(simulate(defs, world, ticks=144, seed=7))
    for frag in ["# A day in the life: harbor_end_slice", "## Mara (", "## Theo* (", "## Ines* (", "**Timeline**",
                 "**Time spent:**", "**Needs at the end**"]:
        assert frag in md


@pytest.mark.parametrize("kw,msg", [({"ticks": 0}, "ticks"), ({"seed": "x"}, "seed"), ({"start": "Monday"}, "day-time"),
                                    ({"tick_minutes": 7}, "divide 1440"), ({"start": "D1 06:05"}, "multiple")])
def test_bad_sim_args(defs, world, kw, msg):
    with pytest.raises(ValueError, match=msg):
        simulate(defs, world, **kw)


def test_tick_size_variants_run(defs, world):
    log = simulate(defs, world, ticks=96, seed=1, tick_minutes=15)
    assert log["meta"]["end"] == "D2 06:00"
