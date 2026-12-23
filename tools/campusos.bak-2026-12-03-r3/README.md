# CampusOS (headless prototype)

Harbor State's in-game PC for *White Hat, Black Tricks*: a virtual filesystem, a teaching shell, a sandboxed Python runner, labs with hidden grading, a Habits/faction engine, a toy AI defender, and a localhost JSON service Unreal Engine 5 can talk to. Pure standard library, no paid dependencies.

## Safety model
- Player code is **never** `exec()`/`eval()`/`compile()`d. `sandbox.py` parses it with `ast`, rejects everything outside a whitelist (no imports, classes, lambdas, `_`-names, attributes other than a few str/list/dict methods), then walks the tree with its own interpreter. Caps: AST size, steps, call depth, collection/string size, total allocation, output, wall time.
- No real filesystem: only the in-memory `VirtualFS` (paths clamp at the virtual `/`; `/etc`, `/usr`, grades are read-only to the player).
- No real network: `HarborNet` is a closed registry of fictional `*.harborstate.edu` hosts; any other name or IP is rejected, nothing is resolved or connected.
- The server binds `127.0.0.1` only (a non-loopback host raises).
- `RunnerBackend` is the pluggable protocol (`run(source, calls, limits) -> RunResult`). `ASTRunner` is the default; `WasmRunner` is a stub for Wasmtime + CPython-WASI and can drop in without changing the protocol.

## Layout
| File | Role |
|---|---|
| `vfs.py` | `VirtualFS` (+ JSON snapshots), `HarborNet` |
| `sandbox.py` | `RunnerBackend`, `ASTRunner`, `WasmRunner` stub, limits |
| `labs.py` | `intro_python_01` (Grade Calculator), `harbornet_diag_00` (Ping Report); hidden tests, grades, unlocks |
| `shell.py` | `ls cat pwd cd mkdir rm edit run submit lab ping scan help` |
| `reputation.py` | 7-faction punch-up / punch-down ledger (respect and notoriety never cancel) |
| `habits.py` | NPC schedule/boundary state machine; Mara at the Student Union counter |
| `defender.py` | deterministic rule+score defender over fictional telemetry |
| `session.py` | one object holding all state; command dispatcher; session snapshots |
| `server.py`, `cli.py`, `campusos` | NDJSON TCP server, CLI, launcher script |
| `tests/` | pytest suite |

## Run
```bash
cd /workspace/college-hacker-game/tools/campusos
./campusos shell                         # interactive teaching shell
./campusos batch requests.ndjson         # or '-' for stdin; one protocol request per line
./campusos serve --port 0                # ephemeral port; prints {"campusos":"listening","host":"127.0.0.1","port":N,"token":"..."}
# equivalent without the launcher:
PYTHONPATH=/workspace/college-hacker-game/tools /workspace/gamedev/venv/bin/python -m campusos serve
```
Tests: `cd tools/campusos && /workspace/gamedev/venv/bin/pytest`

## Protocol (newline-delimited JSON over TCP)
Every request must carry the per-launch `token` (from the first stdout line; checked with `secrets.compare_digest` before any command runs; missing/wrong -> `{"ok":false,"error":"unauthorized"}`). The first line that is not a JSON object closes the connection and nothing after it is executed.
Request `{"id":1,"token":"<token>","cmd":"exec_shell","args":{"line":"ping lms.harborstate.edu"}}\n`
Response `{"id":1,"ok":true,"result":{...},"events":[...]}\n` or `{"id":1,"ok":false,"error":"..."}\n`.
Events are structured and ordered by `seq`: `grade_written`, `lab_passed`, `tool_unlocked`, `reputation_changed`, `visit_counted`, `tier_changed`, `boundary_changed`, `defender_alert`.

| cmd | args |
|---|---|
| `hello` | - |
| `exec_shell` | `line`, optional `content` (file text for `edit`) |
| `run_lab` | `lab_id`, optional `start: true` to write starter files |
| `snapshot_save` / `snapshot_load` | `snapshot` (the whole-session JSON; validated and applied atomically) |
| `record_action` | `faction`, `direction` up/down, `visibility` public/private, `magnitude` |
| `reputation` | - |
| `npc_interact` | `npc: "mara"`, `t` (in-game minutes, day 0 = Monday), `jules_location`, `kind` order/conversation/help_task/linger, `tone` kind/teasing/curt/cruel, `pushy` |
| `npc_position` | `npc`, `t` |
| `defender_ingest` | `event` or `events` `[{kind, src, host}]` |
| `defender_train` | `name`, `sequence` (list of telemetry kinds) |

## Connecting from UE5
1. Spawn the process (`FPlatformProcess::CreateProc` on `tools/campusos/campusos serve`, or the venv python with `-m campusos serve` and `PYTHONPATH=.../tools`) with its stdout piped.
2. Read the first stdout line, parse JSON, take `port` and `token`.
3. Open a TCP socket (`FSocket`/`ISocketSubsystem`) to `127.0.0.1:<port>`, write one JSON request per line (each with `"token"`), read one JSON line per response. Treat `events` as game-side triggers (unlock a verb, play the alert UI).
4. Store the `snapshot_save` result inside your `USaveGame` as a JSON string and feed it back with `snapshot_load`.
5. Kill the process on shutdown.

## Notes
- Mara: Tue-Sat shift 13:00-21:00 at `student_union_counter`, last bus 21:20-21:50, else `offsite`. Her position is a pure function of the schedule; there is no follow/seek action. At most one qualifying visit per shift. Cruelty -> `withdrawn` for 2 days (still at her counter, refuses him), then `caution` for a day, then `open`; pushing twice escalates the same way.
- Hidden lab tests live only in `labs.py`, never in the VFS or in responses (only a failed count is returned).
- The interpreter intentionally supports a small Python subset (functions, loops, if, list comprehensions, f-strings, basic str/list/dict methods). Widening it means adding to the whitelists in `sandbox.py` and a test for each addition.
- Defender learner: `NLMS` (normalized LMS, exact with `Fraction`; `mu` in (0,2), `eps` > 0) and a promotion gate (`Defender.propose_model`): a retrained candidate replaces the live model only if its high-harm recall >= live recall and precision >= 1/2.
