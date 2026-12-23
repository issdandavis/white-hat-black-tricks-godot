import json
import socket
import urllib.error

import pytest

from helpers import FakeOpenAI
from llmplay.client import ChatClient, LLMAuthError, LLMError, scrub
from llmplay.frames import Frame
from llmplay.fakebridge import tiny_png
from llmplay import prompts

KEY = "sk-test-SECRET-0123456789"


class Resp:
    def __init__(self, status=200, body=None, headers=None):
        self.status = status
        self._b = json.dumps(body if body is not None else completion("hi")).encode()
        self.headers = headers or {}

    def read(self):
        return self._b

    def getcode(self):
        return self.status

    def close(self):
        pass


def completion(text, pt=11, ct=5):
    return {"model": "m", "choices": [{"message": {"role": "assistant", "content": text}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": pt, "completion_tokens": ct, "total_tokens": pt + ct}}


def http_error(code, msg="boom", headers=None):
    return urllib.error.HTTPError("http://x/v1/chat/completions", code, msg, headers or {}, __import__("io").BytesIO(json.dumps({"error": {"message": msg}}).encode()))


class Opener:
    def __init__(self, *seq):
        self.seq, self.reqs, self.timeouts = list(seq), [], []

    def __call__(self, req, timeout=None):
        self.reqs.append(req)
        self.timeouts.append(timeout)
        x = self.seq.pop(0) if len(self.seq) > 1 else self.seq[0]
        if isinstance(x, BaseException):
            raise x
        return x


def mk(opener, **kw):
    sleeps = []
    c = ChatClient("https://api.example.com/v1/", KEY, "test-model", opener=opener, sleep=sleeps.append, backoff=1.0, max_backoff=20, **kw)
    c.sleeps = sleeps
    return c


MSGS = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]


def test_payload_state_only_and_headers():
    op = Opener(Resp())
    c = mk(op, json_mode=True, temperature=0.1, max_tokens=123)
    r = c.chat(MSGS)
    assert r.text == "hi" and r.usage == {"prompt": 11, "completion": 5, "total": 16}
    req = op.reqs[0]
    assert req.full_url == "https://api.example.com/v1/chat/completions"
    assert req.get_header("Authorization") == "Bearer " + KEY
    body = json.loads(req.data)
    assert body["model"] == "test-model" and body["messages"] == MSGS and body["max_tokens"] == 123 and body["temperature"] == 0.1
    assert body["response_format"] == {"type": "json_object"} and body["stream"] is False
    assert op.timeouts[0] == 60.0


def test_payload_without_json_mode_has_no_response_format():
    body = mk(Opener(Resp())).build_payload(MSGS)
    assert "response_format" not in body


def test_payload_vision_blocks():
    png = tiny_png()
    msgs = prompts.build_messages("sys", [], "look at this", [Frame("first", png), Frame("third", png)])
    op = Opener(Resp())
    mk(op).chat(msgs)
    body = json.loads(op.reqs[0].data)
    content = body["messages"][-1]["content"]
    assert content[0] == {"type": "text", "text": "look at this"}
    assert [b["type"] for b in content[1:]] == ["image_url", "image_url"]
    assert content[1]["image_url"]["url"].startswith("data:image/png;base64,iVBOR")


def test_retry_on_429_honours_retry_after_then_succeeds():
    op = Opener(http_error(429, "slow down", {"Retry-After": "3"}), Resp())
    c = mk(op)
    r = c.chat(MSGS)
    assert r.attempts == 2 and c.sleeps == [3.0]
    assert c.totals.retries == 1 and c.totals.calls == 1


def test_retry_on_5xx_exponential_backoff_and_gives_up():
    op = Opener(http_error(503), http_error(502), http_error(500), http_error(500))
    c = mk(op, max_retries=3)
    with pytest.raises(LLMError) as e:
        c.chat(MSGS)
    assert e.value.attempts == 4 and e.value.kind == "server"
    assert len(c.sleeps) == 3 and 1.0 <= c.sleeps[0] < 1.2 and 2.0 <= c.sleeps[1] < 2.4 and 4.0 <= c.sleeps[2] < 4.8
    assert c.totals.errors == 1


def test_retry_after_is_capped():
    c = mk(Opener(http_error(429, "x", {"Retry-After": "9999"}), Resp()))
    c.chat(MSGS)
    assert c.sleeps == [20.0]


def test_auth_errors_are_not_retried():
    op = Opener(http_error(401, "bad key"))
    c = mk(op)
    with pytest.raises(LLMAuthError):
        c.chat(MSGS)
    assert len(op.reqs) == 1 and c.sleeps == []


def test_other_4xx_not_retried():
    op = Opener(http_error(404, "no such model"))
    with pytest.raises(LLMError) as e:
        mk(op).chat(MSGS)
    assert e.value.status == 404 and len(op.reqs) == 1


def test_json_mode_dropped_when_host_rejects_it():
    op = Opener(http_error(400, "response_format is not supported by this model"), Resp())
    c = mk(op, json_mode=True)
    r = c.chat(MSGS)
    assert r.text == "hi" and r.attempts == 1 and c.json_mode is False
    assert "response_format" in json.loads(op.reqs[0].data) and "response_format" not in json.loads(op.reqs[1].data)


def test_timeout_and_network_errors_are_retried():
    op = Opener(socket.timeout("timed out"), urllib.error.URLError("conn refused"), Resp())
    c = mk(op, max_retries=3)
    assert c.chat(MSGS).attempts == 3


def test_timeout_gives_up_with_kind():
    c = mk(Opener(socket.timeout("t")), max_retries=1)
    with pytest.raises(LLMError) as e:
        c.chat(MSGS)
    assert e.value.kind == "timeout"


def test_latency_and_token_totals():
    t = iter([0.0, 0.5, 1.0, 1.25, 2.0, 2.0])
    c = ChatClient("https://x/v1", KEY, "m", opener=Opener(Resp(), Resp(body=completion("b", 7, 3))), sleep=lambda s: None, clock=lambda: next(t))
    a, b = c.chat(MSGS), c.chat(MSGS)
    assert a.latency_s == 0.5 and b.latency_s == 0.25
    assert (c.totals.prompt_tokens, c.totals.completion_tokens, c.totals.total_tokens, c.totals.calls) == (18, 8, 26, 2)


def test_content_blocks_and_empty_and_garbage():
    body = completion("x")
    body["choices"][0]["message"]["content"] = [{"type": "text", "text": "ab"}, {"type": "text", "text": "cd"}]
    assert mk(Opener(Resp(body=body))).chat(MSGS).text == "abcd"
    body["choices"][0]["message"]["content"] = "  "
    with pytest.raises(LLMError):
        mk(Opener(Resp(body=body))).chat(MSGS)
    with pytest.raises(LLMError) as e:
        mk(Opener(Resp(body={"nope": 1}))).chat(MSGS)
    assert e.value.kind == "bad_response"


def test_usage_missing_is_zero():
    body = completion("x")
    del body["usage"]
    assert mk(Opener(Resp(body=body))).chat(MSGS).usage["total"] == 0


def test_key_never_in_errors_or_repr():
    c = mk(Opener(http_error(500, "upstream echoed " + KEY + " Authorization: Bearer " + KEY)), max_retries=0)
    with pytest.raises(LLMError) as e:
        c.chat(MSGS)
    assert KEY not in str(e.value) and KEY not in repr(c)
    assert KEY not in scrub("Bearer " + KEY + " " + KEY, KEY)


def test_real_http_roundtrip_with_urllib():
    srv = FakeOpenAI(lambda body: '{"action":"observe"}', statuses=[(429, {"Retry-After": "0"}), (503, {})])
    try:
        c = ChatClient(srv.base_url, KEY, "m", sleep=lambda s: None, json_mode=True)
        r = c.chat(MSGS)
        assert r.text == '{"action":"observe"}' and r.attempts == 3 and r.usage["total"] == 120
        last = srv.requests[-1]
        assert last["path"] == "/v1/chat/completions" and last["headers"]["authorization"] == "Bearer " + KEY
        assert last["body"]["model"] == "m"
    finally:
        srv.stop()
