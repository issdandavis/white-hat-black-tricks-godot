# Player Build Mode (Godot 4.7) — live, Fortnite-style building with an SAO "system" feel

Drop-in addon: `addon/player_build/` → copy to `res://addons/player_build/` (or any folder) in the game.
100% original code and shaders, MIT (see `LICENSE`). Kit props come from Graphy 2's World Graphics Kit
(`res://world_kit`, original/CC0 only, read at runtime); without the kit every prop falls back to a primitive.

## Controls (Build Mode)
| Key | Action |
|---|---|
| **B** | toggle Build Mode (movement + camera keep working; the game's soft marker moves to **N** while the builder is installed) |
| **Tab** | STRUCTURES ↔ PROPS |
| **1–6** | hotbar (wall, floor/deck, ramp/stairs, roof/canopy, bridge/platform, doorway wall) |
| **Q / E**, **[ / ]**, mouse wheel | previous / next piece |
| **R** | rotate 90° (15° in fine snap) |
| **G** | fine snap on/off (grid 4 m ↔ 0.5 m) |
| **Left click / F** | place (left click also captures the mouse) |
| **Right click / X** | remove the aimed piece (only while the mouse is captured; uncaptured right-drag still orbits the camera) |
| **Z** | undo (256 deep, place and remove) |
| **Ctrl+S** | save to `user://live_builds/<slot>.json` |

Aim = screen-centre ray, clamped to 2.5–18 m from the player, snapped to the 4 m grid and to the ground (heightmap or
physics). Walls/doorways snap to the aimed cell edge; floors/ramps/roofs stack by level (4 m). Ghost is cyan when valid and
pulses crimson↔amber when blocked (overlaps a piece, or would trap the player); the status card says why.

## Pieces (all with StaticBody3D collision, layer 1 | 1<<9)
wall 3.8×3.8 m · floor/deck 4×4×0.2 · ramp/stairs 4 m rise over 4 m · gable roof/canopy · 2-cell bridge/platform with rails ·
doorway wall (1.4×2.6 m opening). Footprints/heights are generated from `world_build/model.py` (`STRUCTURE_PIECES`) into
`pieces.json`, and a pytest fails if they drift.

## SAO look
- `shaders/sao_holo_ghost.gdshader` — holographic ghost: face-edge wireframe, scrolling scanlines, Fresnel rim, flicker.
- `shaders/sao_snap_ring.gdshader` — ground snap ring + hex reticle under the ghost.
- `shaders/sao_materialize.gdshader` (+ `_overlay` for kit props) — 0.35 s wireframe → solid with an upward light sweep;
  removal plays the reverse dissolve + CPUParticles3D cyan shards rising (0.45 s).
- `sao_build_hud.gd` + `shaders/sao_glass.gdshader` — frosted-glass panels, #5CE1E6 borders: SYSTEM CALL :: CARDINAL BUILD,
  STRUCTURES / PROPS tabs, hotbar rows, SNAP: GRID 4m, ROTATE, UNDO, SAVE TO WORLD, status card, crosshair, toast
  `[SYSTEM] Structure materialized — N pieces saved`.

## Signals (audio hooks for MELON DIABLO)
`piece_placed(id, record)`, `piece_removed(id, record)`, `mode_toggled(on)`, `menu_tick(kind)` (select / category / snap /
rotate / undo / save / blocked / error / mode), plus `build_saved(path, count)`, `placement_blocked(reason)`.

## Wiring
```gdscript
# main.gd, after setup_input() and day_one.setup(self):
var player_build: PlayerBuildController
player_build = PlayerBuildController.new().setup(self, player, player.camera, {"slot": "playtest"})
# optional: {"heightmap": world_kit_root.heightmap, "kit_path": "res://world_kit", "toggle_key": KEY_B}
```
AI playtesters: `PlayerBuildBridgeAdapter` (see the handoff note for the 15-line AgentBridge snippet).
World import: `wb import-live <live.json> --world <dir> --agent player` (see `shared-tools/world_build/README.md`).

## Verify
`python3 tools/player_build_godot/verify/run_verify.py` — refuses to start while any Godot runs; builds a scratch project
(`/workspace/player-build-check`), runs 83 Build Mode checks, the world_build round trip, 22 export checks in Godot and the
screenshots (`verify/shots/`), and fails on any engine ERROR/WARNING. Report: `verify/verify_report.json`.

## Known limits
- Ctrl+S: S still nudges the player back for that frame.
- A bridge that straddles a world_build region border can't be imported (use `--skip-outside` or a region layout that fits).
- Fine-snap pieces import as-is; world_build overlap checks are 2D footprints with vertical extents (not mesh-accurate).
