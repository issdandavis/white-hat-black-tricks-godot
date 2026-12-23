#!/usr/bin/env python3
"""ingame_ide_mcp: MCP server that lets agents code inside White Hat, Black Tricks' in-game IDE (MIT, original).

  python3 server.py [--session PATH] [--client NAME] [--builtin]

Stdio transport. Uses the official mcp SDK (MCPServer, mcp>=2) when it is importable (e.g. .venv/bin/python),
otherwise (or with --builtin) a small built-in MCP JSON-RPC implementation with no dependencies.
It wraps the game's local IDE API (127.0.0.1, token from user://ingame_ide/api_session.json). The token is never
printed or logged. Exit codes: 0 normal end of input, 2 bad arguments.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ide_client import IdeClient  # noqa: E402
from tools import ToolBox, as_text, list_tools  # noqa: E402

SERVER_NAME = "ingame-ide"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSIONS = ["2025-06-18", "2025-03-26", "2024-11-05"]
INSTRUCTIONS = ("Code inside the game's in-game IDE. Files are virtual (paths like /home/jules/x.harbor). "
                "HarborScript: let x = 1, fn f(a) { return a }, if/else, while, for v in range(n), print(...). "
                "Every action shows an 'agent typing' indicator to the player.")


class BuiltinServer:
    """Minimal MCP server over newline-delimited JSON-RPC 2.0 (stdio transport)."""

    def __init__(self, box: ToolBox):
        self.box = box
        self.initialized = False

    def handle(self, msg):
        if isinstance(msg, list):                       # JSON-RPC batch (older protocol revisions)
            out = [r for r in (self.handle(m) for m in msg) if r is not None]
            return out or None
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method", ""), str):
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid request"}}
        mid = msg.get("id")
        method = msg.get("method", "")
        params = msg.get("params") or {}
        is_note = "id" not in msg
        if is_note:
            if method == "notifications/initialized":
                self.initialized = True
            return None
        try:
            result = self._dispatch(method, params)
        except _RpcError as e:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": e.code, "message": str(e)}}
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    def _dispatch(self, method: str, params: dict):
        if method == "initialize":
            want = params.get("protocolVersion")
            return {"protocolVersion": want if want in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                    "instructions": INSTRUCTIONS}
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": list_tools()}
        if method == "tools/call":
            name = params.get("name")
            if not isinstance(name, str):
                raise _RpcError(-32602, "tools/call needs a tool name")
            args = params.get("arguments", {})
            args = {} if args is None else args
            if not isinstance(args, dict):
                raise _RpcError(-32602, "arguments must be an object")
            result, is_err = self.box.call(name, args)
            if is_err and result.get("error") == "unknown_tool":
                raise _RpcError(-32602, "unknown tool: %s" % name)
            return {"content": [{"type": "text", "text": as_text(result)}], "structuredContent": result, "isError": is_err}
        if method in ("resources/list", "prompts/list"):
            return {method.split("/")[0]: []}
        raise _RpcError(-32601, "method not found: %s" % method)

    def serve(self, inp=sys.stdin, out=sys.stdout) -> int:
        for line in inp:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
            else:
                reply = self.handle(msg)
            if reply is not None:
                out.write(json.dumps(reply, ensure_ascii=False) + "\n")
                out.flush()
        return 0


class _RpcError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--session", help="path to api_session.json (default: $INGAME_IDE_SESSION or newest Godot user dir)")
    ap.add_argument("--client", help="name shown in the in-game agent indicator (default $INGAME_IDE_CLIENT or mcp-agent)")
    ap.add_argument("--builtin", action="store_true", help="use the built-in MCP implementation even if the SDK is installed")
    o = ap.parse_args(argv)
    box = ToolBox(IdeClient(o.session, o.client))
    if not o.builtin:
        try:
            import sdk_server
        except ImportError:
            sdk_server = None
        if sdk_server is not None and sdk_server.available():
            return sdk_server.serve(box)
    return BuiltinServer(box).serve()


if __name__ == "__main__":
    sys.exit(main())
