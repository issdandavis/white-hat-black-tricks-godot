import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from PIL import Image

from arcadeh.vision import (Budget, MockVision, OpenAIVision, VisionError, key_status, make_backend, parse_json_reply, scrub)

FAKE_KEY = "xai-TESTKEY-not-real-0123456789abcdef"


def test_offline_is_none():
    assert make_backend("offline") is None


def test_unknown_backend():
    with pytest.raises(VisionError):
        make_backend("nope", env={})


def test_missing_key_message_names_env_not_value():
    with pytest.raises(VisionError, match="XAI_API_KEY is not set"):
        make_backend("grok", env={})


def test_repr_and_public_never_show_key():
    v = OpenAIVision("grok", env={"XAI_API_KEY": FAKE_KEY})
    assert FAKE_KEY not in repr(v) and FAKE_KEY not in json.dumps(v.public())
    assert v.public()["key_source"] == "XAI_API_KEY"


def test_key_status_presence_only():
    ks = key_status({"XAI_API_KEY": FAKE_KEY})
    assert ks["XAI_API_KEY"] == "set" and ks["HF_TOKEN"] == "unset"
    assert FAKE_KEY not in json.dumps(ks)


def test_scrub():
    assert FAKE_KEY not in scrub(f"bad key {FAKE_KEY}", FAKE_KEY)
    assert "hf_***" in scrub("token hf_abcdefghijklmnop", "")


def test_parse_json_reply():
    assert parse_json_reply('```json\n{"a": 1}\n```') == {"a": 1}
    with pytest.raises(VisionError):
        parse_json_reply("no json here")


def test_mock_scenarios():
    with pytest.raises(VisionError):
        MockVision("weird")
    m = MockVision("agree", Budget(1))
    assert m.ask("V1", "", [], {"detected": 3}) == {"first_attack_frame": 3}
    assert m.ask("V1", "", [], {"detected": 3}) is None     # over budget


class _H(BaseHTTPRequestHandler):
    seen = []
    mode = "ok"

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _H.seen.append({"auth": self.headers.get("Authorization"), "body": body})
        if _H.mode == "err":
            self.send_response(401)
            self.end_headers()
            self.wfile.write(json.dumps({"error": {"message": f"invalid key {FAKE_KEY}"}}).encode())
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"choices": [{"message": {"content": '{"first_attack_frame": 3}'}}]}).encode())

    def log_message(self, *a):
        pass


@pytest.fixture
def http_server():
    srv = HTTPServer(("127.0.0.1", 0), _H)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    _H.seen.clear()
    _H.mode = "ok"
    yield f"http://127.0.0.1:{srv.server_address[1]}/v1"
    srv.shutdown()


def test_openai_vision_sends_images_and_auth(http_server):
    v = OpenAIVision("grok", base_url=http_server, env={"XAI_API_KEY": FAKE_KEY})
    out = v.ask("V1", "which frame?", [Image.new("RGB", (8, 8))], {})
    assert out == {"first_attack_frame": 3}
    req = _H.seen[0]
    assert req["auth"] == "Bearer " + FAKE_KEY
    content = req["body"]["messages"][1]["content"]
    assert content[0]["type"] == "text" and content[1]["image_url"]["url"].startswith("data:image/png;base64,")
    assert req["body"]["response_format"] == {"type": "json_object"}


def test_openai_vision_http_error_is_scrubbed(http_server):
    _H.mode = "err"
    v = OpenAIVision("grok", base_url=http_server, env={"XAI_API_KEY": FAKE_KEY})
    assert v.ask("V2", "read", [Image.new("RGB", (8, 8))], {}) is None
    assert v.errors and "401" in v.errors[0] and FAKE_KEY not in json.dumps(v.public())


def test_live_backend_end_to_end_with_rubric(http_server, default_capture):
    from arcadeh.rubric import evaluate
    v = OpenAIVision("local", model="any-vl", base_url=http_server, env={})
    r = evaluate(default_capture, v)
    assert r["vision"]["calls"] <= 10
    assert r["items"]["V1"]["model"]["asks"] >= 1
