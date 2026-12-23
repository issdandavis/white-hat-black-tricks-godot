"""CLI: `serve` (localhost NDJSON server), `shell` (interactive), `batch FILE|-`."""
from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .server import CampusOSServer
from .session import CommandError, Session


def _print_events(events: List[dict]) -> None:
    for e in events:
        print("  [event]", json.dumps(e, sort_keys=True))


def run_shell(session: Session, inp=None, out=None) -> None:
    inp, out = inp or sys.stdin, out or sys.stdout
    print(session.shell.vfs.read("/etc/motd"), end="", file=out)
    for line in inp:
        line = line.rstrip("\n")
        if line.strip() in ("exit", "quit"):
            break
        r = session.handle("exec_shell", {"line": line})
        print(r["result"]["output"], file=out)
        for e in r["events"]:
            print("  [event]", json.dumps(e, sort_keys=True), file=out)


def run_batch(session: Session, lines, out=None) -> int:
    out = out or sys.stdout
    """Each non-empty line is a protocol request; prints one response per line."""
    bad = 0
    for raw in lines:
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        try:
            req = json.loads(raw)
            r = session.handle(req.get("cmd"), req.get("args"))
            resp = {"id": req.get("id"), "ok": True, **r}
        except (ValueError, CommandError, AttributeError) as e:
            bad += 1
            resp = {"ok": False, "error": str(e)}
        print(json.dumps(resp), file=out)
    return 1 if bad else 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="campusos")
    sub = p.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("serve", help="NDJSON server on 127.0.0.1")
    s.add_argument("--port", type=int, default=0, help="0 = ephemeral (default)")
    sub.add_parser("shell", help="interactive teaching shell")
    b = sub.add_parser("batch", help="run NDJSON requests from a file or '-'")
    b.add_argument("file")
    a = p.parse_args(argv)
    if a.mode == "serve":
        srv = CampusOSServer(port=a.port)
        host, port = srv.address
        # One machine-readable line so a parent (UE5) can learn the port and the
        # per-launch auth token (required on every request).
        print(json.dumps({"campusos": "listening", "host": host, "port": port, "token": srv.token}), flush=True)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            srv.server_close()
        return 0
    if a.mode == "shell":
        run_shell(Session()); return 0
    f = sys.stdin if a.file == "-" else open(a.file, encoding="utf-8")
    try:
        return run_batch(Session(), f)
    finally:
        if f is not sys.stdin: f.close()


if __name__ == "__main__":
    sys.exit(main())
