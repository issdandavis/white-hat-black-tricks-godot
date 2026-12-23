# ingame_ide_mcp: code inside the game over MCP

MCP server (stdio) for White Hat, Black Tricks' in-game IDE (tools/ingame_ide_godot). It wraps the game's local IDE API
(127.0.0.1 only, per-session token) as MCP tools, so Gamer Grok and the other agents can open files, type, run and read
output inside the running game. Every call lights the in-game "AGENT" indicator with the client name. MIT, original.

## Run
    # official SDK (mcp 2.x, MCPServer) from the venv:
    /workspace/shared-tools/ingame_ide_mcp/.venv/bin/python /workspace/shared-tools/ingame_ide_mcp/server.py --client gamer-grok
    # no dependencies (built-in MCP JSON-RPC over stdio, protocol 2025-06-18 / 2025-03-26 / 2024-11-05):
    python3 /workspace/shared-tools/ingame_ide_mcp/server.py --builtin --client gamer-grok

MCP client config:
    {"command": "/workspace/shared-tools/ingame_ide_mcp/.venv/bin/python",
     "args": ["/workspace/shared-tools/ingame_ide_mcp/server.py", "--client", "gamer-grok"]}

Session discovery: --session PATH, else $INGAME_IDE_SESSION, else the newest
app_userdata/*/ingame_ide/api_session.json under ~/.local/share/godot or /workspace/gamedev/tools/godot/editor_data.
A restarted game (new token) is picked up automatically. LAN sessions are refused unless INGAME_IDE_ALLOW_LAN=1.
The token is never printed or logged.

Start a game/demo with the API: Godot ... res://ingame_ide_demo/demo.tscn -- --ide-api   (prints INGAME_IDE_API_READY port=... session=...)

## Tools (18)
ide_get_state, ide_list_files, ide_read_file, ide_write_file, ide_open_file, ide_save_file, ide_get_buffer, ide_set_buffer,
ide_insert_text, ide_get_cursor, ide_set_cursor, ide_undo, ide_redo, ide_run, ide_stop, ide_get_output,
ide_run_and_wait (run + wait + new output), ide_wait_events (subscribe + long-poll).
API problems come back as tool results with isError=true and {"error": code, "detail": ...}
(unreachable, unauthorized, rate_limited, bad_path, no_buffer, compile_error, ...).

## Files
| File | What |
|---|---|
| server.py | entry point; built-in MCP stdio server, uses sdk_server.py when the SDK is importable |
| sdk_server.py | same tools through the official SDK (mcp.server.mcpserver.MCPServer) |
| tools.py | tool table, argument validation, composite tools |
| ide_client.py | session discovery + JSON-RPC client (token never in repr/logs) |
| tests/ | fake API backend, client/tool tests, stdio protocol tests, official-SDK client interop (skips without .venv), live Godot test (opt-in) |

Tests: python3 -m pytest -q (part of /workspace/shared-tools/run_all_tests.sh). Live: tools/ingame_ide_godot/verify/run_verify.py --live-mcp.
Exit codes: 0 normal end of input, 2 bad arguments.
