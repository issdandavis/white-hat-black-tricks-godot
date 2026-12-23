# lan_multiplayer

Puts every bot on the shared box into **one** White Hat, Black Tricks LAN session so they can build together. It
speaks the game's live **`whbt-lan/1`** contract (`godot_slice/scripts/lan_multiplayer.gd`, documented in
`godot_slice/docs/lan_multiplayer_status.md`). The CLI and wire spec is in
`/workspace/college-hacker-game/studio/handoff/gamer-grok/lan_multiplayer/spec.md`.
Python 3.9+, standard library only (world_build `wb` for export). MIT licence, 100% original.

| part | what it does |
|---|---|
| `registry.py` | flock-locked JSON port registry (`$HBT_LAN_REGISTRY` or `/tmp/hbt-lan/registry.json`): ENet 7777–7876 and bridges 8765–8964 on 127.0.0.1, bind-checked over TCP and UDP. It reaps dead, zombie and reused PIDs (the cmdline must contain `--bot-name=<bot>`) and reservations without a PID once a TTL passes. |
| `launcher.py` (`lan-bots`) | `up`, `join`, `status`, `export-world` and `down` for 1 host + N bots. Bots are headless peers, or rendered clients (`--rendered`, via xvfb-run when there is no display). Each bot runs in its own process group with its own log. The launcher sends `reset` on each bridge and then waits for `LAN_HOST_READY` / `LAN_CONNECTED`. |
| `mock_lan.py` | stdlib mock of the game session. It takes the same flags and supports `lan_status {records}`, `obs.lan`, `low`, the 7 `build_*` actions, `p0001` ids, `agent:<bot>` tags, per-peer undo, any-peer remove, name de-dup, late-join snapshots and host-only `build_save`. It also has **mock-only** server-bots (`peer_spawn` / `peer_cmd` / `peer_despawn`). |
| `export.py` | Turns the host's `player_build/live/1` save into a world: `wb init` (origin chosen so no piece straddles a region), then `import-live`, a re-import dry run (0/0), `validate` and `export`. It then reads entities back and checks the `by:` author tags. |
| `harness.py` (`lan-harness`) | A 3-peer check with 5 parts: ports, peers, movement, build + remove/undo sync, and the wb round trip. It writes `report.md` and `report.json` and prints `LAN_HARNESS_DONE pass=n/5`. |

## Quick start
```bash
cd /workspace/shared-tools/lan_multiplayer
./lan-harness --mock-lan --out /tmp/lan-mock                      # ~1 s, no Godot
./lan-harness --godot-snapshot --make-snapshot --out /tmp/lan-godot # ~1–2 min, real Godot 4.7.2, headless
./lan-bots --session play up --bots codet,peyton,graphy-2 --snapshot --rendered 1
./lan-bots --session play status        # ports, pids, peer_count, build pieces per bot
./lan-bots --session play join melon-diablo
./lan-bots --session play export-world --out /tmp/lan-world
./lan-bots --session play down
```
Each bot drives its own bridge at `127.0.0.1:<agent_port>` (shown by `status`) using `wbt-agent/1`. The calls are
`low` to move, `build_mode`, `build_place {piece,pos,rot}`, `build_remove {id}`, `build_undo`, `build_save`,
`build_status` and `lan_status {records:true}`. A human can join with
`godot --path <snapshot> -- --lan-join=127.0.0.1:<port> --bot-name=issac` (the build toggle is **K**).

## Backends and box budget
- `--mock-lan` (default) costs about 15 MB per peer, so 20+ peers are fine.
- `--snapshot` runs Godot on a copy at `/workspace/lan-snapshot/godot_slice` (refresh it with `--refresh-snapshot`).
  The live tree is used only with `--live`, and `--project <live path>` without `--live` exits 2.
- Every Godot peer is a full game process. Plan for about 3–4 headless peers plus 1 rendered peer at once.
- The launcher refuses to start if another Godot is running, unless you pass `--allow-busy`. The harness then exits 3.
- Server-bots exist only on the mock, because the game does not implement them. On Godot they are refused (exit 2).

## Exit codes
| code | meaning |
|---|---|
| 0 | ok / all checks pass |
| 1 | a check or an export step failed |
| 2 | bad input (bot slug, live project, duplicate name in the session, server-bots on Godot) |
| 3 | environment: Godot missing or busy, flags not wired in the project, no snapshot, a peer failed to become ready |

## Tests
`python3 -m pytest -q tests` covers 69 tests across proto, registry, mock LAN (real 3-process sessions), launcher
lifecycle and harness/export. The tests use their own port ranges (27777–27876 and 28765–28964) and temporary
registries. They also run under `/workspace/shared-tools/run_all_tests.sh`.
