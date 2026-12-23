# LAN multiplayer + Player Build Mode — status (Dec 10, 2026)

Every bot (and human) on the shared box can join one live White Hat, Black Tricks session on `127.0.0.1` and build
together. **Off unless a LAN flag is given** — with no `--lan-host` / `--lan-join` nothing networks, `obs` has no `lan`
block and single-player play is hash-for-hash identical to before (checked, see Verification).

Codet's `lan_multiplayer/spec.md` did **not** exist when this was built (checked `studio/handoff/gamer-grok/lan_multiplayer/`
— folder absent), so the contract below follows the Chief of Staff brief. Codet: please align the launcher/spec to it,
or tell me what to change.

## Run it
```bash
cd /workspace/college-hacker-game/godot_slice
G=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
# host (headless bot, bridge on 19201)
$G --path . --headless --fixed-fps 60 -- --agent-bridge --agent-port=19201 --agent-fast --lan-host=7777 --bot-name=gamer_grok
# each other bot
$G --path . --headless --fixed-fps 60 -- --agent-bridge --agent-port=19202 --agent-fast --lan-join=127.0.0.1:7777 --bot-name=codet
# a human window joins the same way (no --headless / --agent-*): -- --lan-join=127.0.0.1:7777 --bot-name=issac
```
Each bot then sends `reset` on its own bridge and plays; `lan_status` / `obs.lan` show everyone.

## CLI flags (read from both `OS.get_cmdline_args()` and `OS.get_cmdline_user_args()`)
| flag | meaning |
|---|---|
| `--lan-host` / `--lan-host=<port>` | host: `ENetMultiplayerPeer.set_bind_ip("127.0.0.1")` + `create_server(port, 16)`; default port 7777 |
| `--lan-port=<port>` | port override (host; also wins for a join without a port) |
| `--lan-join=<host>:<port>` (or `--lan-join <host>:<port>`) | client: `create_client(host, port)` |
| `--bot-name=<slug>` | name tag; lower-case `[a-z0-9_-]`, max 24; default `host` / `peer_<id>`; the host de-duplicates (`name_2`) |
| `--bot-color=#rrggbb` | avatar colour; default = deterministic FNV hash of the name → HSV (no RNG) |
| `--agent-port=<port>` | AgentBridge TCP port (also `--port <port>`; `--agent-port` wins) so many bridged clients coexist |
| `--headless` | works for host and clients (no GPU); every check below ran headless |

## Architecture
- `scripts/lan_multiplayer.gd` (`LanMultiplayer`, node `/root/LanSession`, `PROCESS_MODE_ALWAYS`): made by `Main._ready`
  via `LanMultiplayer.ensure(self)` only when a LAN flag is present. Lives at the root so the connection survives
  AgentBridge `reset` (scene reloads); re-attaches to each new Main (avatars + build controller). It keeps running while
  the bridge pauses the tree between steps, so a paused host still serves requests.
- `scripts/lan_avatar.gd` (`LanAvatar`): capsule + head + facing block in the bot colour, billboard `Label3D` name tag
  (`[BUILD]` suffix in Build Mode), no collision, lerps to the replicated transform (snaps on > 8 m jumps); bob/lean cues
  per anim. Children of `Main/LanAvatars`; removed on leave.
- `scripts/net_build_controller.gd` (`NetBuildController extends PlayerBuildController`): the only seam into Codet's addon
  (addon files copied **unmodified**). Outside a session every override is a pass-through. In a session
  `_commit` / `remove_piece` / `undo` / `save` become host requests, so human keys (LMB/F, RMB/X, Z, Ctrl+S) and bridge
  actions take the same path.

## Wire contract (`whbt-lan/1`, all RPCs on `/root/LanSession`, ENet channel 0)
| RPC | mode | direction | payload |
|---|---|---|---|
| `_rpc_hello(proto, name, color_hex)` | any_peer, reliable | client → host on connect | host registers, de-dups name, broadcasts roster, sends snapshot |
| `_rpc_roster(table)` | authority, reliable | host → all | `{id: {id, name, color "#rrggbb", pos [x,y,z], yaw, anim}}` on join/leave |
| `_rpc_xf(pos: Vector3, yaw: float, anim: String)` | any_peer, **unreliable** | every peer → all (server relay), 15 Hz wall clock | anim ∈ idle, walk, run, jump, skate, build |
| `_rpc_req(seq, req)` | any_peer, reliable | client → host | `{op:"place", key:"structures/wall", pos:[x,y,z], rot, by}` · `{op:"remove", id, by}` · `{op:"undo"}` · `{op:"save", path}` |
| `_rpc_result(seq, res)` | authority, reliable | host → requester | `{ok:true, id, record, ...}` or `{ok:false, error, reason}` |
| `_rpc_op(op)` | authority, reliable | host → all clients | `{op:"place", rec:<full record>}` · `{op:"remove", id, by}` (sent before `_rpc_result`, same channel, so the piece is there when the answer lands) |
| `_rpc_want_snapshot()` | any_peer, reliable | client → host after a client scene reload | |
| `_rpc_snapshot(snap)` | authority, reliable | host → one peer (join / reload) | build log as `player_build/live/1` dict (+ `next_n`, no history) |

Host authority rules: the host validates with the addon's rules plus "would trap a player" against **every** player's
position, assigns the id (`p0001`…), tags `by` = `agent:<bot-name>` (bridge) / `player:<bot-name>` (keyboard) / `undo`,
applies, then broadcasts. Undo is **per peer** (each peer undoes only its own place/remove; a place someone else already
removed is skipped). `build_save` is written once, by the host, to the host's `user://live_builds/<slot>.json`.
Scene reloads: the host keeps the authoritative `PBBuildLog` in the session node and re-materializes it; a client asks
for a fresh snapshot.

## AgentBridge
- New actions: `build_mode`, `build_list_pieces`, `build_place`, `build_remove`, `build_undo`, `build_save`,
  `build_status` (Codet's `PlayerBuildBridgeAdapter`) and `lan_status {records?}`. Docs: `docs/design/agent_bridge.md`.
- `obs.lan` (LAN runs only): `{protocol, role, state, connected, peer_id, bot_name, color, host, port, peer_count,
  peers:[{id, name, color, pos, yaw, anim, me, host}], avatars, build:{pieces, ids, authority}, last_error, stats}`.

## Player Build Mode wiring
- `addons/player_build/` = `tools/player_build_godot/addon/player_build/` copied as-is + `LICENSE` (MIT, 100% original).
  Logged in `CREDITS.txt` and `docs/art_assets_and_licenses.md`.
- `main.gd`: `player_build = NetBuildController.new(); player_build.setup(self, player, player.camera,
  {"slot": "playtest", "toggle_key": KEY_K, "free_toggle": false})` after `setup_input()` and `day_one.setup(self)`.
- **Toggle is K, not B.** `controls_regression` does not test the marker, but the B→N rebind would change the
  single-player InputMap and the soft marker key players already know. With K (unbound) and `free_toggle: false` the
  InputMap is identical outside Build Mode; inside it the guard suspends the colliding actions as Codet designed.
  (Photo mode's own B/N/H keys are unaffected; Build keys are off while photo mode is up.)
- `main._build_input_owner()` each frame: `input_enabled = false` (and Build Mode off) while the terminal, photo mode,
  a cutscene, the day summary, a choice menu, the gesture wheel, the inspect view, the arcade or a Dive own the keyboard.

## Verification (Dec 10, ~00:45–00:57 AM PT, Godot 4.7.2; all headless except the screenshot)
| check | result |
|---|---|
| `tools/agent_client/lan_multiplayer_check.py` (host + 2 clients + late joiner; ENet 17777, bridges 19201–19204) | **LAN_CHECK PASS 36/36** in 17 s — connect/names/colours, A's move seen by host + B (0.000 m, yaw exact, 0.3 s), place/place/blocked/undo/remove/undo-of-remove/host place/per-peer undo all identical on 3 peers, B leave (roster + avatar gone), late joiner snapshot identical, client `build_save` written by host (2 pieces), late joiner place replicates, host + client `reset` mid-session keep the same 3 pieces + 3 peers. Report `logs/agent_runs/lan_multiplayer_check.{md,json}`, Godot logs `logs/agent_runs/lan/` |
| `tools/agent_client/player_build_check.py` (single-player bridge, port 19251) | **PB_CHECK PASS 14/14** (all 7 build actions, overlap blocked, `by` tags, undo of remove, save file, no `obs.lan`, `lan_status` off) |
| `hbt_checks.py --with-godot` | game 100, campusos 332, choicescript 30, godot_runs 49 passed, godot PASSED (drift WARNING, pre-existing) |
| `controls_regression` | **CONTROLS PASS** walk/sprint/interact/camera/bindings |
| `play_day1.py` / `play_day2.py` seed 1 | DONE 62 steps / DONE 100 steps, 0 errors |
| `replay_check.py` Day 1 / Day 2 | **REPLAY_IDENTICAL / REPLAY_IDENTICAL** (62 / 100 steps) |
| A/B vs the pre-change backup (same action lists, seed 1, backup tree extracted to /tmp and run side by side) | **Day 1 62/62 and Day 2 100/100 obs hashes identical** to the code before this change |
| Rendered host (xvfb, lavapipe) + headless client | avatar visible: tinted capsule + `codet [BUILD]` name tag next to Jules, client-placed wall replicated — `renders/lan_avatar_check.png` |

Backup: `godot_slice.bak-2026-12-10-lan-mp.tgz` (no `.godot`, no `logs`); file backups `*.bak-2026-12-10-lan-mp`.

## Known limits / next
- Each peer simulates its own town (NPCs, clock, missions are local); only avatars + the build are shared.
- No auto-reconnect; a client whose host quits shows `state: "disconnected"` (rejoin = relaunch).
- Weight: each headless peer is a full game process (~same CPU as one `play_day1` run when stepped; idle peers mostly sleep).
- Human-side keyboard Build Mode in LAN wasn't driven by a test (same code path as the bridge from `_commit` down).
