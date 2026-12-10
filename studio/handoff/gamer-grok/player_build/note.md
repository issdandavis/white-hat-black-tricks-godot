# Player Build Mode — handoff for Gamer Grok (Dec 9, 2026)

Owner ask: "give the player the tools to build the environment like in fortnight while we play test it … feel like
sword art online". Staged, verified, **not wired** (godot_slice untouched — wiring is yours).

- Addon: `tools/player_build_godot/addon/player_build/` → copy to `godot_slice/addons/player_build/`
- Docs: `tools/player_build_godot/README.md` (controls, pieces, shaders) · License: `tools/player_build_godot/LICENSE` (MIT)
- Verify: `python3 tools/player_build_godot/verify/run_verify.py` (refuses to start while any Godot runs) → `verify/verify_report.json`
- Screenshots: `verify_ghost_hud.png`, `verify_built_structure.png` (here and in `tools/player_build_godot/verify/shots/`)
- World import: `wb import-live <live.json> --world <dir> --agent player` (shared-tools/world_build, 36 new pytest)

## 1. Wiring (main.gd)
```gdscript
var player_build: PlayerBuildController   # field

# in _ready(), AFTER setup_input() and day_one.setup(self) (the builder reads the finished InputMap):
player_build = PlayerBuildController.new().setup(self, player, player.camera, {"slot": "playtest"})
# options: "heightmap": <WKHeightmap or anything with height_at(x, z)>, "kit_path": "res://world_kit",
#          "toggle_key": KEY_B, "toggle_rebind": KEY_N, "free_toggle": true, "hud": true
```
Optional: `player_build.load_build("user://live_builds/playtest.json")` on load; `player_build.input_enabled = false`
while the terminal / photo mode / cutscenes own the keyboard (the adapter still works).

## 2. AgentBridge (agent_actions.gd) — 15 lines
```gdscript
# a) add to HIGH so `unknown_action` hints list them:
const HIGH := [ ...existing..., "build_mode", "build_list_pieces", "build_place", "build_remove",
	"build_undo", "build_save", "build_status"]

# b) in run(), inside `match action:` (before the final return):
		"build_mode", "build_list_pieces", "build_place", "build_remove", "build_undo", "build_save", "build_status":
			return PlayerBuildBridgeAdapter.new(main.get("player_build")).handle(action, req)

# requests (all return {"ok": true, "result": {...}} or {"ok": false, "error": {code, message}}):
#   build_mode {"on": true} · build_list_pieces {} · build_status {} · build_undo {}
#   build_place {"piece": "wall", "pos": [x, y, z], "rot": 90}  or  {"piece": "floor", "cell": [i, k], "level": 1}
#               walls/doorways by cell: add "edge": "N|E|S|W"
#   build_remove {"id": "p0007"} or {"aim": true} · build_save {"slot": "grok_run"}
# AI pieces are tagged by "agent:<req.by or grok>" in the saved file; same validation as the human (no overlaps, no self-trap).
```

## 3. Audio hooks (MELON DIABLO)
`player_build.piece_placed(id, record)` · `piece_removed(id, record)` · `mode_toggled(on)` ·
`menu_tick(kind)` with kind = select / category / snap / rotate / undo / save / blocked / error / mode ·
also `build_saved(path, count)`, `placement_blocked(reason)`. Suggested: crystalline "materialize" chime, glassy shatter,
SAO menu open/close swoosh, soft UI tick, low "denied" buzz for blocked.

## 4. Key collisions (read this)
Build Mode borrows keys the game uses. While Build Mode is ON the guard removes these actions' events from the
InputMap and puts the exact same events back when it ends (verified): interact (E), punch (F), board (Q), drop_board (G),
marker, slower/faster ([ ]), skip_hour (T), manual (Ctrl), planner (J), dive_attack (mouse 1 + F), dive_parry (mouse 2 + C),
dive_rise_step (R), dive_logout (E), dive_heavy_mod. Movement, sprint, jump and camera keys are never touched.

**B = soft marker.** Godot 4.7 reports `is_action_just_pressed` even if the action is released/unbound later in the
same frame, and day_one polls it, so the B press can't be cancelled. The builder therefore moves the soft marker
**B → N** at setup (only if N is free; restored if the controller is freed). If you'd rather keep B for the marker,
pass `{"toggle_key": KEY_<x>}` (e.g. KEY_H or KEY_F3) and the marker stays on B. Other notes:
- R also opens the gesture wheel via a raw key check in `gesture_wheel._unhandled_input`; the builder consumes R in
  `_input` (set_input_as_handled), so the wheel won't open in Build Mode.
- Right click removes only when the mouse is captured; uncaptured right-drag still orbits.
- Ctrl+S: S still nudges the player back for that one frame.
- Left click places and captures the mouse (same as main.gd does).

## 5. Saving → world
`Ctrl+S` / `build_save` → `user://live_builds/<slot>.json` (schema `player_build/live/1`; world-space positions,
4 m grid, footprints matching `world_build/model.py`). Toast: `[SYSTEM] Structure materialized — 12 pieces saved`.
Then: `wb import-live ~/.local/share/godot/app_userdata/<project>/live_builds/playtest.json --world <dir> --agent player`
→ ops with ids `lb.<build>.<piece>`, tags `live_build`, `joint:<build>`, `abs_y`; re-running syncs (moves/deletes),
never duplicates; backups `ops.jsonl.bak-<date>-live-<HHMMSS>`; `wb export` gives chunks with StaticBody3D collision.

## 6. Verification (Godot 4.7.2, xvfb + lavapipe, scratch project /workspace/player-build-check)
- Build Mode scene: **83/83 checks, 0 engine errors, 0 warnings** — B toggle without moving/camera loss, InputMap suspend +
  exact restore, marker not fired, F/left-click place, grid + ground snap, reach clamp, R/G/Q/E/[ ]/wheel/1-6/Tab,
  overlap + self-trap blocking (ghost blocked state), materialize 0.35 s, shatter shards, Z undo, 12-piece structure,
  walking up the ramp to the deck (y≈4), bridge collision ray, Ctrl+S file, reload equality, all 7 adapter commands.
- world_build round trip: import 12 placed (2 regions, joint across the border) → re-import 12 unchanged / 0 ops →
  validate 0 errors 0 warnings (with the kit catalog) → export 4 chunks.
- Export check in Godot: **22/22** — all 12 pieces at the saved pose (0.0000 m error), 10/10 structures with
  StaticBody3D, roof / deck (y=4.0) / ramp (y=2.0) raycasts hit.
- Kit folder checksummed before/after: unchanged.

## 7. License table (100% original, MIT)
| Files | What | Author / source | License |
|---|---|---|---|
| `addon/player_build/*.gd` (8 scripts) | controller, grid, log, pieces, FX, input guard, HUD, bridge adapter | written for this project | MIT |
| `addon/player_build/shaders/*.gdshader` (5) | holo ghost, snap ring, materialize (+overlay), glass | written for this project | MIT |
| `addon/player_build/pieces.json` | piece table (generated from world_build/model.py) | written for this project | MIT |
| procedural meshes | all structure meshes are built in code (ArrayMesh) | written for this project | MIT |
| `verify/` scripts + scenes | verification, screenshots | written for this project | MIT |
| `world_build/live_import.py`, structure builtins, tests | import-live | written for this project | MIT |
| HUD font | `ThemeDB.fallback_font` = Godot 4 built-in default (Open Sans SemiBold), not shipped in the addon | Godot Engine (thirdparty) | SIL OFL 1.1, already in every Godot export |
| Kit props (runtime, optional) | Graphy 2's World Graphics Kit — only entries whose catalog license is original/CC0 are offered | Graphy 2 | original / CC0 |
No third-party code, textures, sounds or SAO assets; the "SAO feel" is original shapes, colours and motion only.
