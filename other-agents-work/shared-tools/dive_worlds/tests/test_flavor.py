import json

import pytest

from dive_worlds.flavor import FlavorEnvError, FlavorInputError, MockFlavor, flavor, make_client, strip_flavor
from dive_worlds.generator import generate
from dive_worlds.validate import errors, validate

SECRET = "xai-TESTSECRET-0123456789abcdef"


def world():
    return generate(seed=4, rank="C", theme="neon_night_market")


def test_mock_ok_merges_and_keeps_mechanics():
    w = world()
    before = json.dumps(w)
    nw, rep = flavor(w, MockFlavor("ok"), {"provider": "mock", "model": "mock-flavor"})
    assert json.dumps(w) == before                       # input untouched
    assert json.dumps(strip_flavor(nw)) == before         # only flavour added
    n = sum(len(f["rooms"]) for f in w["floors"])
    assert rep["accepted"] == n and not rep["rejected"]
    assert nw["flavor"]["world_blurb"]
    assert all(r["flavor"]["title"] for f in nw["floors"] for r in f["rooms"])
    assert not errors(validate(nw))


def test_mock_batches():
    w = generate(seed=4, rank="S", theme="tower_floor")
    c = MockFlavor("ok")
    _, rep = flavor(w, c, {"provider": "mock"}, batch=5)
    n = sum(len(f["rooms"]) for f in w["floors"])
    assert c.calls == -(-n // 5) == rep["calls"]


def test_banned_and_long_rejected():
    nw, rep = flavor(world(), MockFlavor("banned"), {"provider": "mock"})
    assert any("banned" in r["why"] for r in rep["rejected"])
    assert not errors(validate(nw))
    _, rep2 = flavor(world(), MockFlavor("long"), {"provider": "mock"})
    assert any("longer than" in r["why"] for r in rep2["rejected"])


def test_malformed_reply_counted():
    nw, rep = flavor(world(), MockFlavor("malformed"), {"provider": "mock"})
    assert rep["accepted"] == 0 and rep["batch_errors"]


def test_unknown_mock_scenario():
    with pytest.raises(FlavorInputError):
        MockFlavor("weird")


def test_missing_key_names_only_the_variable():
    with pytest.raises(FlavorInputError) as e:
        make_client("grok", env={})
    assert "XAI_API_KEY" in str(e.value)


def test_unknown_provider():
    with pytest.raises(FlavorInputError):
        make_client("nope", env={})


def test_real_client_against_loopback_server(fake_llm):
    s = fake_llm("ok")
    c, info = make_client("local", model="fake-model", base_url=s.base_url, env={})
    assert "api_key" not in json.dumps(info)
    nw, rep = flavor(world(), c, info)
    assert rep["accepted"] > 0 and rep["tokens"] > 0
    assert s.requests[0]["path"] == "/v1/chat/completions"
    assert s.requests[0]["body"]["model"] == "fake-model"


def test_key_sent_only_in_header_and_scrubbed_from_errors(fake_llm):
    s = fake_llm("echo_auth_500")
    c, info = make_client("grok", base_url=s.base_url, env={"XAI_API_KEY": SECRET}, max_retries=0)
    assert SECRET not in repr(c) and SECRET not in json.dumps(info)
    with pytest.raises(FlavorEnvError) as e:
        flavor(world(), c, info)
    assert SECRET not in str(e.value)
    assert s.requests[0]["auth"] == "Bearer " + SECRET
    assert SECRET not in json.dumps(s.requests[0]["body"])


def test_auth_error_is_input_error(fake_llm):
    s = fake_llm("auth_401")
    c, info = make_client("grok", base_url=s.base_url, env={"XAI_API_KEY": SECRET})
    with pytest.raises(FlavorInputError) as e:
        flavor(world(), c, info)
    assert SECRET not in str(e.value)


def test_garbage_reply_from_server(fake_llm):
    s = fake_llm("garbage")
    c, info = make_client("local", model="m", base_url=s.base_url, env={})
    _, rep = flavor(world(), c, info)
    assert rep["accepted"] == 0 and rep["batch_errors"]
