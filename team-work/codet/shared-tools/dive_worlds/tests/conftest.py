import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))


@pytest.fixture
def tool_dir():
    return TOOL


class FakeLLM:
    """Loopback OpenAI-compatible server. mode: ok | echo_auth_500 | auth_401 | garbage."""

    def __init__(self, mode="ok"):
        self.mode = mode
        self.requests = []
        fake = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(n) or b"{}")
                fake.requests.append({"path": self.path, "auth": self.headers.get("Authorization"), "body": body})
                if fake.mode == "auth_401":
                    return self._send(401, {"error": {"message": "bad key " + str(self.headers.get("Authorization"))}})
                if fake.mode == "echo_auth_500":
                    return self._send(500, {"error": {"message": "boom, you sent " + str(self.headers.get("Authorization"))}})
                user = body["messages"][-1]["content"]
                rooms = json.loads(user.split("ROOMS_JSON:", 1)[1])["rooms"]
                if fake.mode == "garbage":
                    content = "I cannot comply, but here is a poem."
                else:
                    content = json.dumps({"world_blurb": "A bright, odd little Dive.",
                                          "rooms": {r["id"]: {"title": "Neat " + r["label"], "blurb": "A short original blurb."} for r in rooms}})
                return self._send(200, {"choices": [{"message": {"content": content}, "finish_reason": "stop"}],
                                        "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30}, "model": "fake"})

            def _send(self, code, obj):
                b = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

        self.httpd = HTTPServer(("127.0.0.1", 0), H)
        self.port = self.httpd.server_address[1]
        self.t = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.t.start()

    @property
    def base_url(self):
        return f"http://127.0.0.1:{self.port}/v1"

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


@pytest.fixture
def fake_llm():
    servers = []

    def make(mode="ok"):
        s = FakeLLM(mode)
        servers.append(s)
        return s
    yield make
    for s in servers:
        s.close()


def run_cli(args, env_extra=None, cwd=None):
    import subprocess
    env = dict(os.environ)
    env.pop("XAI_API_KEY", None)
    if env_extra:
        env.update(env_extra)
    p = subprocess.run([str(TOOL / "dive-gen")] + list(args), capture_output=True, text=True, env=env, cwd=cwd, timeout=300)
    return p
