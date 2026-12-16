"""Tiny wbt-agent/1 client: one JSON object per line over TCP on 127.0.0.1. MIT."""
import json
import socket
import time


class BridgeError(Exception):
    pass


class BridgeClient:
    def __init__(self, port, host="127.0.0.1", timeout=10.0):
        self.port = port
        self.host = host
        self.timeout = timeout
        self.sock = None
        self.buf = b""
        self.n = 0

    def connect(self, wait=0.0):
        deadline = time.time() + wait
        while True:
            try:
                self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
                self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                return self
            except OSError as e:
                if time.time() >= deadline:
                    raise BridgeError(f"cannot connect to 127.0.0.1:{self.port}: {e}")
                time.sleep(0.1)

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            finally:
                self.sock = None

    def __enter__(self):
        return self if self.sock else self.connect()

    def __exit__(self, *a):
        self.close()

    def call(self, action, **req):
        if self.sock is None:
            self.connect()
        self.n += 1
        # the bridge echoes "id"; build_remove uses "id" for the piece id, so never overwrite a caller's id
        msg = dict(req, action=action)
        msg.setdefault("id", self.n)
        self.sock.sendall((json.dumps(msg) + "\n").encode())
        while b"\n" not in self.buf:
            try:
                chunk = self.sock.recv(65536)
            except socket.timeout:
                raise BridgeError(f"timeout waiting for {action} on port {self.port}")
            if not chunk:
                raise BridgeError(f"bridge on port {self.port} closed the connection")
            self.buf += chunk
        line, self.buf = self.buf.split(b"\n", 1)
        return json.loads(line)

    def hello(self, wait=15.0):
        """hello, retrying while the bridge still holds a previous client (`busy`: it frees the slot only on its
        next poll, which can lag under CPU load). Reconnects between tries; raises BridgeError after `wait` s."""
        deadline = time.time() + wait
        while True:
            r = self.call("hello")
            if r.get("ok") or (r.get("error") or {}).get("code") != "busy" or time.time() >= deadline:
                if not r.get("ok"):
                    raise BridgeError(f"hello failed: {r.get('error')}")
                return r
            self.close()
            self.buf = b""
            time.sleep(0.25)
            self.connect(wait=2.0)

    def ok(self, action, **req):
        """call() that raises unless ok; returns the full reply."""
        r = self.call(action, **req)
        if not r.get("ok"):
            raise BridgeError(f"{action} failed: {r.get('error')}")
        return r


def probe(port, timeout=1.0):
    """hello on a bridge port -> reply dict, or None."""
    try:
        c = BridgeClient(port, timeout=timeout).connect()
    except BridgeError:
        return None
    try:
        return c.call("hello")
    except (BridgeError, ValueError, OSError):
        return None
    finally:
        c.close()
