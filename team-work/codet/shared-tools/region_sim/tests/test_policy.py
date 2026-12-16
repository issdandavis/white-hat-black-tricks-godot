import http.server
import json
import threading

import pytest

from region_sim.errors import BadInput
from region_sim.policy import LLMPolicy, MockChat, RulePolicy, _extract_json, make_policy

OPTS = [{"id": "a", "summary": "A", "score": 0.5}, {"id": "b", "summary": "B", "score": 0.9},
        {"id": "c", "summary": "C", "score": 0.9}]


def test_rule_picks_best_first_on_ties():
    d = RulePolicy().choose("mayor:x", {}, OPTS)
    assert d["choice"] == "b" and d["source"] == "rule"
    with pytest.raises(BadInput):
        RulePolicy().choose("mayor:x", {}, [])


def test_extract_json_variants():
    assert _extract_json('{"choice": "a"}') == {"choice": "a"}
    assert _extract_json('sure ```json\n{"choice": "b"}\n``` ok') == {"choice": "b"}
    assert _extract_json('pick {"choice": "c", "x": {"y": 1}} thanks')["choice"] == "c"
    assert _extract_json("no json here") is None
    assert _extract_json('{"choice": ') is None


@pytest.mark.parametrize("scenario,expect,source", [("best", "b", "llm"), ("contrarian", "a", "llm"),
                                                    ("fenced", None, "llm"), ("malformed", "b", "fallback"),
                                                    ("bad-id", "b", "fallback")])
def test_mock_scenarios(scenario, expect, source):
    p = LLMPolicy(MockChat(scenario))
    d = p.choose("mayor:x", {"day": 1}, OPTS)
    assert d["source"] == source
    if expect:
        assert d["choice"] == expect
    if source == "fallback":
        assert p.stats["repairs"] == 1 and p.stats["fallback"] == 1


def test_hash_mock_is_deterministic():
    a = [LLMPolicy(MockChat("hash")).choose("mayor:x", {"day": d}, OPTS)["choice"] for d in range(10)]
    b = [LLMPolicy(MockChat("hash")).choose("mayor:x", {"day": d}, OPTS)["choice"] for d in range(10)]
    assert a == b and len(set(a)) > 1


def test_roles_filter_and_budget():
    p = LLMPolicy(MockChat("contrarian"), roles=["site_scout"], max_calls=1)
    assert p.choose("mayor:x", {}, OPTS)["source"] == "rule"
    assert p.choose("site_scout:x", {}, OPTS)["choice"] == "a"
    d = p.choose("site_scout:y", {}, OPTS)
    assert d["source"] == "rule_budget" and d["choice"] == "b"


class _Boom:
    def __init__(self, exc):
        self.exc = exc
        self.totals = MockChat().totals

    def chat(self, messages):
        self.totals.calls += 1
        raise self.exc


class LLMAuthError(Exception):
    pass


def test_provider_errors_fall_back_and_auth_disables():
    p = LLMPolicy(_Boom(LLMAuthError("HTTP 401")))
    d = p.choose("mayor:x", {}, OPTS)
    assert d["source"] == "fallback" and "auth" in p.disabled
    assert p.choose("mayor:x", {}, OPTS)["source"] == "fallback"
    q = LLMPolicy(_Boom(RuntimeError("net down")))
    for _ in range(3):
        q.choose("mayor:x", {}, OPTS)
    assert q.disabled == "3 provider errors"


def test_make_policy_validation(monkeypatch):
    assert make_policy("rule").name == "rule"
    with pytest.raises(BadInput):
        make_policy("dice")
    with pytest.raises(BadInput):
        make_policy("llm", provider="mock", mock_scenario="nope")
    with pytest.raises(BadInput) as e:
        make_policy("llm", provider="grok", env={})
    assert "XAI_API_KEY" in str(e.value)
    with pytest.raises(BadInput):
        make_policy("llm", provider="no_such_provider")


class _FakeOpenAI(http.server.BaseHTTPRequestHandler):
    seen = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _FakeOpenAI.seen.append((self.headers.get("Authorization"), body))
        user = json.loads(body["messages"][-1]["content"])
        pick = min(user["options"], key=lambda o: o["score"])["id"]
        out = {"choices": [{"message": {"content": json.dumps({"choice": pick, "reason": "fake"})},
                            "finish_reason": "stop"}], "usage": {"prompt_tokens": 10, "completion_tokens": 5,
                                                                 "total_tokens": 15}, "model": "fake"}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def test_real_client_path_with_local_server():
    srv = http.server.HTTPServer(("127.0.0.1", 0), _FakeOpenAI)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        url = f"http://127.0.0.1:{srv.server_address[1]}/v1"
        env = {"LOCAL_LLM_API_KEY": "sk-test-secret-123456"}
        p = make_policy("llm", provider="local", model="fake-model", base_url=url, env=env)
        assert "secret" not in repr(p.describe()) and "sk-test" not in json.dumps(p.describe())
        d = p.choose("site_scout:x", {"day": 0}, OPTS)
        assert d == {"choice": "a", "reason": "fake", "source": "llm"}
        auth, body = _FakeOpenAI.seen[-1]
        assert auth == "Bearer sk-test-secret-123456"
        assert body["model"] == "fake-model" and body["messages"][0]["role"] == "system"
        assert p.usage()["calls"] == 1 and p.usage()["total_tokens"] == 15
    finally:
        srv.shutdown()
