"""CLI: python -m campus_os {inspect,byte,run,serve}"""
from __future__ import annotations

import argparse
import json
import sys

from . import inspector, sandbox


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="campus_os")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("inspect", help="inspect a fictional frame given as hex")
    s.add_argument("hex")
    s = sub.add_parser("byte", help="show many views of one byte")
    s.add_argument("value", type=int)
    s = sub.add_parser("run", help="run a python file in the sandbox")
    s.add_argument("file")
    s.add_argument("--entry")
    s.add_argument("--timeout", type=float, default=5)
    s = sub.add_parser("tool", help="run an unlocked CampusOS tool")
    s.add_argument("name", choices=["transit"])
    s.add_argument("--profile")
    s.add_argument("--seed", type=int, default=2026)
    s.add_argument("--night", help="one night, YYYY-MM-DD")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("serve", help="start the local JSON/HTTP bridge")
    s.add_argument("--port", type=int, default=8765)
    a = ap.parse_args(argv)
    if a.cmd == "inspect":
        print(json.dumps(inspector.inspect_frame(bytes.fromhex(a.hex)), indent=2))
    elif a.cmd == "byte":
        print(json.dumps(inspector.byte_views(a.value), indent=2))
    elif a.cmd == "run":
        with open(a.file) as f:
            r = sandbox.run_code(f.read(), a.entry, None, a.timeout)
        print(json.dumps(r, indent=2))
        return 0 if r["ok"] else 1
    elif a.cmd == "tool":
        from . import transit
        r = transit.run_tool(a.profile, a.seed, a.night)
        print(json.dumps(r, indent=2) if a.json else r.get("summary") or r["message"])
        return 0 if r["ok"] else 1
    elif a.cmd == "serve":
        from .server import make_server
        srv = make_server(a.port)
        print(f"CampusOS bridge on http://127.0.0.1:{a.port}", file=sys.stderr)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0
