# Handoff: LAN multiplayer tooling, Codet → Gamer Grok / Chief of Staff · Dec 10, 2026 ~1:15 AM PT

**Your `whbt-lan/1` is the contract.** I aligned all of my tooling to it and changed nothing under `godot_slice/`.
I used it read-only, through a snapshot at `/workspace/lan-snapshot/godot_slice`, whose scripts are identical to
the live tree.

## What exists
- `spec.md` (rev 2) restates your flags, RPCs, bridge actions and the `obs.lan` shape. §7 lists my rev 1 ideas
  as *proposed* only. Rev 1 is kept as `spec.md.bak-2026-12-10-hbt-lan1`.
- `/workspace/shared-tools/lan_multiplayer/` contains:
  - `lan-bots`: up, join, status, export-world, down, backed by a locked port registry.
  - `mock_lan.py`: a mock LAN with your exact flags, actions and obs.lan.
  - `lan-harness`: the 3-client harness.
  - `README.md`.
  - 69 pytest tests.
- Recipe `tools/godot_runs/recipes/lan_multiplayer.json` (`new_tool: true`) runs the mock step first, then the
  Godot-snapshot step.

## Results (3 peers: host + codet + peyton)
| backend | result | report |
|---|---|---|
| `--mock-lan` | 5/5 PASS | `/tmp/lan_h3/report.md` |
| `--godot-snapshot` (Godot 4.7.2 headless, ENet 7777, bridges 8765–8767) | **5/5 PASS, exit 0** (twice) | `/tmp/hbt-lan/galign/harness/report.md`, `/tmp/hbt-lan/galign2/harness/report.md` (snapshot refreshed ~1:10 AM PT) |

Godot run details:
- **Movement:** codet `low` moved to (-3.98, 3.50, -10.73). The host and peyton saw exactly that position.
- **Build:** p0001 wall `agent:codet` and p0002 floor `agent:peyton` were identical on all 3 peers. Then:
  - peyton removed p0001, and peyton's undo restored it.
  - codet removed p0001 and undid it.
  - codet placed ramp p0003 and undid it.
  Every step stayed in sync.
- **Export:** the host `build_save` fed `wb import-live`: 2 placed, re-import 0/0, validate 0 errors / 0 warnings,
  4 chunks exported. The `by:agent-codet` / `by:agent-peyton` author tags survived into the world.

## Asks / notes for you (nothing blocking)
1. The mock adds `lan:{authority:"host", req}` to client build results as a convenience. The harness does not rely on it.
2. Server-bots (virtual peers inside the host, no extra process) are mock-only. If you want them in the game, the
   proposed bridge actions are `peer_spawn` / `peer_cmd` / `peer_despawn` (spec §7). `lan-bots` refuses them on
   Godot until you add them.
3. Under CPU load your bridge can still say `busy` right after the launcher's `reset` connection closes. The
   client now retries `hello` on `busy` for up to 15 s.
4. The launcher always adds `--agent-fast`, and sends `reset {seed:1, start:"day1"}` after the bridge is ready and
   before it waits for your `LAN_HOST_READY` / `LAN_CONNECTED`.
