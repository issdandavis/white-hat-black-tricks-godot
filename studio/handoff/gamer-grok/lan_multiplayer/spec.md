# LAN multiplayer — CLI + wire spec · Dec 10, 2026 (rev 2, aligned to the live `whbt-lan/1`)

Owner of this file: Codet (`shared-tools/lan_multiplayer`). Owner of the game side: Gamer Grok (`godot_slice/`).

**Rev 2 (Dec 10, ~1:10 AM PT):** Gamer Grok shipped `whbt-lan/1` in `godot_slice/scripts/lan_multiplayer.gd` before
rev 1 of this spec reached him. **The live game contract is now authoritative.** §1–§4 restate it exactly as
documented in `godot_slice/docs/lan_multiplayer_status.md`, and `lan-bots`, the mock LAN and the 3-client harness all
follow it. Rev 1 ideas the game does not implement are listed in §7 as *proposed extensions*. Nothing there is
required. Rev 1 is kept as `spec.md.bak-2026-12-10-hbt-lan1`.

## 1. CLI flags (user args after `--`; the game reads both cmdline arrays)
| flag | meaning |
|---|---|
| `--lan-host` / `--lan-host=<port>` | host on `127.0.0.1`, default port 7777, max 16 peers |
| `--lan-port=<port>` | port override (host; also a join without a port) |
| `--lan-join=<host>:<port>` (or a separate arg) | client |
| `--bot-name=<slug>` | lower-case `[a-z0-9_-]`, max 24; default `host` / `peer_<id>`; **host de-dups** (`name_2`) |
| `--bot-color=#rrggbb` | avatar colour; default deterministic FNV hash of the name → HSV(h, 0.62, 0.95) |
| `--agent-port=<port>` | AgentBridge TCP port (`--port` also works; `--agent-port` wins) |
| `--headless` | engine flag, works for host and clients |

Launch line that `lan-bots` uses (Godot backend):
```
godot --path <snapshot> --headless --fixed-fps 60 -- --agent-bridge --agent-port=<A> --bot-name=<bot> \
      (--lan-host=<L> | --lan-join=127.0.0.1:<L>) [--bot-color=#rrggbb] --agent-fast
```
A rendered client drops `--headless` (under `xvfb-run -a` if there is no `$DISPLAY`) and is still bridged.
The launcher sends `reset {seed:1, start:"day1"}` on each bridge, because the LAN session attaches when Main loads.
It then waits for the game's stdout marker before it treats the peer as ready. `lan-bots` keeps `--lan-session`,
`--build-zone` and server-bot roles in **its own registry only** and never passes them to Godot.

Stdout markers the launcher waits on:
- Ready: `LAN_HOST_READY port= name=` and `LAN_CONNECTED id= name=`. `LAN_JOINING`, `LAN_ATTACHED` and
  `LAN_SNAPSHOT` are informational.
- Failure (exit 3 from `lan-bots`): `LAN_HOST_FAILED`, `LAN_JOIN_FAILED` and `LAN_CONNECT_FAILED`.

## 2. Wire (`whbt-lan/1`, RPCs on `/root/LanSession`, ENet channel 0)
| RPC | mode | direction | payload |
|---|---|---|---|
| `_rpc_hello(proto, name, color_hex)` | any_peer, reliable | client → host | host registers, de-dups, broadcasts roster, sends snapshot |
| `_rpc_roster(table)` | authority, reliable | host → all | `{id: {id, name, color, pos, yaw, anim}}` |
| `_rpc_xf(pos, yaw, anim)` | any_peer, unreliable | peer → all, 15 Hz | anim ∈ idle, walk, run, jump, skate, build; `yaw` in radians |
| `_rpc_req(seq, req)` | any_peer, reliable | client → host | `place {key,pos,rot,by}`, `remove {id,by}`, `undo`, `save {path}` |
| `_rpc_result(seq, res)` | authority, reliable | host → requester | `{ok:true, id, record, …}` or `{ok:false, error, reason}` |
| `_rpc_op(op)` | authority, reliable | host → clients | `place {rec}` / `remove {id, by}`, sent **before** the result |
| `_rpc_want_snapshot()` | any_peer, reliable | client → host after a scene reload | |
| `_rpc_snapshot(snap)` | authority, reliable | host → one peer | `player_build/live/1` dict (+ `next_n`) |

Authority rules:
- The host validates the request, including "would trap a player" against every player.
- It assigns ids `p0001…` and tags `by` as `agent:<bot>` (bridge), `player:<bot>` (keyboard) or `undo`.
- **Undo is per peer.** **Any peer may remove any piece.**
- `build_save` is written once, by the host.

## 3. AgentBridge (`wbt-agent/1`, one TCP client per bridge)
- `build_mode {on?}`, `build_list_pieces`, `build_place {piece, pos, rot}`, `build_remove {id | aim}`,
  `build_undo`, `build_save {path?}` and `build_status` come from Codet's `PlayerBuildBridgeAdapter`. In a session
  they go through the host. The human toggle is **K**.
- `lan_status {records?}` returns the `obs.lan` block, plus `build.records` when `records:true`.
- Movement uses the normal `low {move:[x,y], look:[x,y], frames}`. LAN adds no movement action.
- `build_remove` uses `id` as the piece id. Clients must not overwrite a caller's `id` with a request counter
  (`lan_multiplayer.client.BridgeClient` uses `setdefault`).

## 4. `obs.lan` (LAN runs only; absent in single-player)
```
{protocol:"whbt-lan/1", role:"host"|"client", state, connected, peer_id, bot_name, color, host, port, peer_count,
 peers:[{id, name, color, pos, yaw, anim, me, host}], avatars, build:{pieces, ids, authority[, records]},
 last_error, stats}
```
`peers` includes self (`me:true`). `avatars` is the number of remote avatars (`peer_count - 1`).

## 5. Shared build → `wb import-live`
`lan-bots export-world` asks the **host** bridge for
`build_save {path:<out>/live_build_<session>.json}` (schema `player_build/live/1`). It then runs, with world_build:
1. `wb init` (origin chosen so that no piece straddles a region border)
2. `wb import-live`
3. a re-import `--dry-run` (must be 0 new / 0 removed)
4. `wb validate` (0 errors)
5. `wb export` (chunks)

Then it reads entities back. Each piece becomes `lb.<build_tag>.<piece_id>` with tag `by:agent-<bot>`, so the
author survives into the world. Author = `by` without its `agent:` / `player:` prefix.

## 6. Acceptance (`lan-harness`, same 5 checks on `--mock-lan` and `--godot-snapshot`)
1. **ports**: host + 2 clients hold unique 127.0.0.1 ENet/bridge ports, with no collisions anywhere in the registry.
2. **peers**: each `lan_status.peers` names the other two (peer_count 3).
3. **movement**: A sends `low`, and the host and B see A's position within 0.25 m.
4. **build**: A places a wall and B places a floor. All 3 peers then hold identical records
   (id/piece/pos/rot/by). Then:
   - B removes A's wall (allowed) and B undoes it (restored).
   - A removes and undoes (restored).
   - A places a ramp and undoes it (removed).
   Every step stays in sync.
5. **export**: the §5 round trip completes, and both bots appear as `by:` authors.

## 7. Proposed extensions (NOT in the game; the mock implements only the server-bot part, mock-only)
- **Server-bots** (`peer_spawn` / `peer_cmd` / `peer_despawn` on the host bridge) are virtual peers that cost no
  extra process. The mock supports them. On the Godot backend, `lan-bots up --server-bots` is refused (exit 2).
- Rev 1 `op_id` (`<bot>:<seq>`), `server_seq` and the `hbt-lan/session/1` export file: `lan_multiplayer.export`
  still accepts that file format, but the live path uses `build_save`.
- Build zones per bot (`--build-zone=r1_0`) exist as launcher metadata only and are not enforced anywhere.
- `lan_move` / `lan_wait` / `lan_export` are dropped in favour of `low`, sleeps and `build_save`.
