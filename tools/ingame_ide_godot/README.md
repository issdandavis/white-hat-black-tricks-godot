# ingame_ide (Godot 4.7): the in-game coding screen, four ways in

A drop-in IDE for White Hat, Black Tricks (and any Godot 4.7 game). Original work, MIT (see LICENSE). The only outside
asset is the IBM Plex Mono font (SIL OFL 1.1, already listed in art-work/LICENSES.md; licence text in addon/ingame_ide/fonts/OFL.txt).

**One core, four front-ends.** `IdeCore` (buffers, undo/redo, virtual filesystem, run controller, event bus) knows nothing
about input. Keyboard + mouse, VR, the local API and MCP all call `core.execute(command, args, source)`, so they behave the
same and the whole thing is testable headless.

| Way in | How |
|---|---|
| Keyboard + mouse | `IdeDeskStation`: curved desk monitor (SubViewport on a 3D mesh). Mouse rays map analytically to SubViewport pixels: click, drag-select, wheel. Typing, Ctrl+Enter run, Ctrl+. stop, Ctrl+Space complete, Tab snippets, F11 fullscreen, Esc back |
| VR (OpenXR) | `IdeVrRig` + `IdeVrPointer`: curved main panel, holo side panels (files, output, status strip above), virtual keyboard below, laser click/drag, thumbstick scroll, grip to move, stick-X to resize. No XR runtime → `flat_fallback` (same panels, simulated pointers) |
| VR kneeboard | `IdeKneeboard` via `rig.add_kneeboard(off_hand_or_lap, head)`: small output or notes panel, shows on look-down or toggle, pin by grabbing, resizable |
| Local API | `IdeApiServer`: HTTP + JSON-RPC on **127.0.0.1 only** (LAN needs `allow_lan` + a private address; never 0.0.0.0). Per-session random token in `user://ingame_ide/api_session.json`, never printed. Token bucket rate limit, browser `Origin` refused, long-poll events |
| MCP | `/workspace/shared-tools/ingame_ide_mcp` (Python, stdio): wraps the API as 18 `ide_*` tools |

Every non-player action shows a gold **AGENT** chip in the IDE and an "AGENT TYPING" label over the monitor.

## Sandbox
In-game code never touches the OS, network, real files or Godot internals:
- **HarborScript** (`.harbor`): `harbor_script.gd`, a compiler + resumable stack VM in GDScript. Builtins are a fixed whitelist; files are the in-game VFS; the game can add plain-data host functions (`register_host_function`). Limits: 200k steps, 3 s CPU, 64 call depth, 1024 stack, 10k-char strings, 10k-item lists, 500 output lines, 32 file writes per run. Time-sliced (4000 steps / 4 ms per frame) so the game never hitches.
- **Python** (`.py`): `IdeCampusAdapter` reuses godot_slice's existing `CampusBridge` (duck-typed) → the CampusOS Python sandbox (`campus_os/sandbox.py`). Needs `main()`.
- **VFS**: `IdeVfs` rejects `..`, `~`, `res://`, `user://`, drive letters, backslashes, NUL, dotfiles; size/count caps; saves one JSON file under `user://`.

## Files
| Path | What |
|---|---|
| `addon/ingame_ide/ingame_ide.gd` | `IngameIde` (Node): the one node to add. Owns the core, ticks it, saves files, builds front-ends |
| `addon/ingame_ide/ide_core.gd` | `IdeCore`: the command API (`COMMANDS`), run controller, events, agent indicator, completion + snippets |
| `addon/ingame_ide/ide_buffer.gd`, `ide_vfs.gd` | text buffer + undo/redo; virtual filesystem |
| `addon/ingame_ide/harbor_script.gd`, `harbor_adapter.gd`, `campus_adapter.gd`, `ide_language_adapter.gd` | languages behind one adapter interface |
| `addon/ingame_ide/ide_panel.gd`, `ide_code_view.gd`, `ide_virtual_keyboard.gd`, `ide_theme.gd` | UI (dark theme, gold + teal accents) |
| `addon/ingame_ide/ide_world_screen.gd`, `ide_screen_math.gd` | SubViewport-on-mesh + ray/UV maths (flat + curved) |
| `addon/ingame_ide/ide_desk_station.gd`, `ide_vr_rig.gd`, `ide_vr_pointer.gd`, `ide_api_server.gd` | the front-ends |
| `demo/` | dorm desk + curved monitor + gamepad + VR layout. `--shots=DIR`, `--ide-api [--ide-port=N]` |
| `tests/` | headless checks (`tests.tscn`) |
| `verify/run_verify.py` | scratch project → import → tests → optional live MCP → screenshots → `verify_report.json` |

## Use
```gdscript
var ide := IngameIde.new()
add_child(ide)
var desk := ide.make_desk_station(world, pc_transform)     # then desk.open(camera) on interact, desk.closed -> unfreeze
ide.use_campus_bridge(terminal.bridge)                      # optional: .py files run through CampusOS
ide.start_api()                                             # optional: agents / MCP (127.0.0.1 + token)
```
Verify: `python3 tools/ingame_ide_godot/verify/run_verify.py --live-mcp` (waits for other agents' Godot to finish).
Wiring for godot_slice: `studio/handoff/gamer-grok/ingame_ide/note.md`.

## Lab mode + embodied agents (Dec 16 2026)
See studio/handoff/gamer-grok/ingame_ide/note.md, update section at the bottom. Lab mode: lab_start / lab_submit / terminal commands, side panel + VR Lab panel. The API is always available but embodied: spawn_character, list_stations, sit, then IDE/lab calls with the session; stand to leave. MCP has 33 tools.

## Lab mode + embodied agents (Dec 16 2026)
See studio/handoff/gamer-grok/ingame_ide/note.md, update section at the bottom. Lab mode: lab_start / lab_submit / terminal commands, side panel + VR Lab panel. The API is always available but embodied: spawn_character, list_stations, sit, then IDE/lab calls with the session; stand to leave. MCP has 33 tools.
