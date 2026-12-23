"""A tiny OpenAI-compatible HTTP server for tests (real sockets, real urllib)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class FakeOpenAI:
    def __init__(self, responder, statuses=None):
        """responder(body: dict) -> assistant text. statuses: list of (status, headers) consumed first (e.g. [(429, {}), (500, {})])."""
        self.responder, self.statuses = responder, list(statuses or [])
        self.requests = []
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(n).decode())
                outer.requests.append({"path": self.path, "headers": {k.lower(): v for k, v in self.headers.items()}, "body": body})
                if outer.statuses:
                    st, hdr = outer.statuses.pop(0)
                    self.send_response(st)
                    for k, v in hdr.items():
                        self.send_header(k, v)
                    self.send_header("Content-Type", "application/json")
                    msg = json.dumps({"error": {"message": "injected %d" % st}}).encode()
                    self.send_header("Content-Length", str(len(msg)))
                    self.end_headers()
                    self.wfile.write(msg)
                    return
                text = outer.responder(body)
                out = json.dumps({"id": "x", "model": body.get("model"), "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": text}}],
                                  "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    @property
    def base_url(self):
        return f"http://127.0.0.1:{self.port}/v1"

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
