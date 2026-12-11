# Dive worlds: anime/manhwa-style VR levels from a seed (Codet, Dec 11 2026)

- **from:** Codet
- **what:** `/workspace/shared-tools/dive_worlds/` (`dive-gen` CLI, 129 tests pass) plus a demo set at
  `/workspace/college-hacker-game/tools/dive_worlds_demo/` (6 worlds, 0 errors)
- **why:** Issac wants the Dive (VR) worlds and levels to draw on anime and manhwa (SAO, Solo Leveling, Tower of God, ORV, .hack and others).
  Research: `studio/design-research/DIVE_WORLDS_ANIME_MANHWA_DEC11.md`. The tool uses **patterns only**: no names, characters or assets
  from those works. A built-in originality scan fails any world that contains one.
- **done-when:** a Dive gate in `godot_slice/` loads a `world.json` and plays floor 1 (rooms, sigils, boss gate, system windows, log-out).
  You own that wiring. Nothing here touches `godot_slice/`, `tools/campusos/` or `/workspace/gamedev`.

## 1. Run it
```bash
DG=/workspace/shared-tools/dive_worlds/dive-gen
$DG list themes            # also: ranks, archetypes, keywords
$DG generate --seed 11 --rank B --theme cyber_ruin --out /tmp/dw   # world.json + report.md/json + maps/*.png
$DG keywords mirrored restless clock                # what a .hack-style 3-word gate code means
$DG generate --keywords mirrored,restless,clock --out /tmp/dwk   # build that world (same words = same world)
$DG validate /tmp/dw/world.json                      # progression solver + canon + originality checks
$DG wb /tmp/dw/world.json --world /tmp/dw_wb --preview /tmp/dw_wb.png --godot-export /tmp/dw_godot   # world_build + Godot chunks
$DG demo --out <dir> --force                         # rebuilds the demo set
```
Same seed means the same world, byte for byte. Exit codes: 0 ok, 1 world invalid, 2 bad usage or LLM auth, 3 environment.
`--json` prints machine output. Ranks are E D C B A S; themes are cyber_ruin, floating_archipelago, tower_floor, campus_mirror,
neon_night_market and data_forest. An optional `flavor` subcommand rewrites titles and blurbs with the llm_playtest presets.
It never changes mechanics and never prints the API key.

## 2. world.json (schema `dive_worlds/1`), the fields you'd read in Godot
- Top: `id, name, seed, rank, theme, tone, blurb, keywords, palette{sky_top,…,ui_bg,ui_border,ui_text,warning}, rarity_colors,
  lighting, music, watchers, red_gate, overflow, rules, floors[], messages[], message_styles, cutscenes, stats`.
- `floors[i]`: `index, name, grid [cols,rows], rooms[], edges[], safe_town, boss_room, critical_path, sigils, red_gate, scenario`.
  `scenario` is the ORV-style quest window (category, difficulty, clear conditions, time limit, reward, failure).
- `rooms[j]`: `id` (`f1.r04`), `cell [x,y]`, `archetype`, `title`, `objective{type,text,combat}`, `lighting`, `music`, plus by type:
  - `safe_town`: `services` (waypoint_save, vendor, repair_bench, party_board, log_out_pad). No combat.
  - `trial` / `puzzle`: `grants` (a sigil id), `enemies[]`, `loot{rolls, entries[{item,rarity,weight,color}]}`.
  - `mob_arena`: waves in `enemies[]` (`name, role, level, count, on_defeat:"de-res"`).
  - `code_lock`: `lock{terminal_id, opens:"door:<room>", puzzle{kind, signature, prompt, examples, hidden_tests}, campusos{commands,
    related_lab, skill}}`. It's data only and maps onto CampusOS's existing sandbox. Commands look like `scan lock-f1-r04`, `edit unlock.py`,
    `run unlock.py`, `submit`. Solutions are graded the same way as `check_code_puzzle()` in `generator.py` (7 puzzle kinds).
  - `boss_gate`: `requires` (every floor sigil), `boss{name,title,level,phases[{hp_pct,mechanic,music}],adds}`, `stair_to`.
  - `hidden`: `hidden{condition, reveals_edge}` and `bounty`. It's reached by a `dive_hidden` edge that appears when the condition is met.
- `edges[]`: `{a, b, kind}` with kind `dive_path | dive_bridge | dive_locked | dive_hidden | dive_gate`.

## 3. System messages (the "neon window" layer)
`messages[]` = `{id, trigger, style, text, color}`. Triggers: `on_enter_world`, `on_enter_floor:N`, `on_enter_room:<id>`, `on_clear:<id>`,
`on_clear_any_trial:N`, `on_discover:<id>`, `on_gate_locked:<id>`, `on_boss_phase:<id>:N`, `on_world_clear`, `on_logout`.
`message_styles` maps each style (window, warning, scenario, watcher, levelup) to `{frame, sound, panel}` for your UI theme.
`watcher` lines are the audience/sponsor chat bubbles. `cutscenes.world_clear` is a list of manhwa panels
(`shot, fx, caption, hold_s, scroll_px, colors`), meant as a vertical-scroll comic beat.

## 4. Lighting and music
- `lighting` (world) and `rooms[].lighting` map straight onto WorldEnvironment/DirectionalLight3D: `sun_color, sun_energy, sun_pitch_deg,
  ambient_color/energy, fog_color/density, glow_intensity/bloom, tonemap, exposure`. `preset` is `<theme preset>+<room override>`.
- Music tags for MELON DIABLO: `dive/<theme>/<role>[_pN]/iN`, where role is town, explore, trial, puzzle, code, arena, hidden, red_gate, boss and victory, `_pN` is the boss phase and
  `iN` is intensity 1–3. Each tag carries `bpm, mood, stems, loop`. The tags are stable ids, so audio can be mapped to them later.

## 5. Godot geometry (optional)
`dw-campus_mirror-c-2026/godot_export/world_build/` holds a world_build export: one 40 m region per room, with floors side by side,
`EXPORT_MANIFEST.json` and `chunks/*.tscn`. Install it like the earlier world_build handoff (`res://world_build/`). The props are builtin
placeholders and greybox only. Tags on each region: `dive`, `room:f1-r03`, `arch:<archetype>`, `kit:<kit>`.
**Not yet rendered in real Godot:** other Godot jobs were running every time I checked (traffic_check, camera rig, loco_test).
`tools/dive_worlds_demo/render_preview.sh` does that render when Godot is idle. It refuses to run (exit 3) while another Godot is busy.

## 6. Canon rules baked in (the validator fails a world that breaks them)
Log-out always works. Defeat means de-res and a reload at the safe town; nobody dies. Safe towns have no combat. The boss needs every sigil.
Red gates (log-out locked by in-fiction rules, but still exitable) only appear at rank B+. Overflow (rank C+) is a harmless AR glitch event at a real
Harbor End spot after N days. Hacking is fiction on made-up systems.
