# Dive worlds demo (dive-gen, Dec 11 2026)

Made with `/workspace/shared-tools/dive_worlds/dive-gen demo --out tools/dive_worlds_demo --force` (rebuildable any time;
same seeds = same worlds). Research behind it: `studio/design-research/DIVE_WORLDS_ANIME_MANHWA_DEC11.md`.

| folder | world | what to look at |
|---|---|---|
| `dw-cyber_ruin-b-11/` | Ironbloom Yard, rank B cyber ruin, 3 floors | `maps/world_card.png`, `maps/floor_1.png` |
| `dw-floating_archipelago-c-5/` | Driftwind Moorings, rank C, light bridges | `maps/floor_1.png` |
| `dw-tower_floor-a-3/` | Spiral Floor, rank A, 4 floors | `maps/world_card.png` |
| `dw-campus_mirror-c-2026/` | Mirror Union, rank C, Harbor State reflected wrong | `maps/world_card.png`, `wb_preview.png`, `godot_export/world_build/` (Godot chunk scenes) |
| `dw-neon_night_market-s-8/` | Paper-Moon Crossing, rank S, 5 floors | `maps/floor_1.png` |
| `dw-campus_mirror-c-...-mirrored-restless-clock/` | keyword world from the gate code `mirrored . restless . clock` | `maps/world_card.png` |

Each folder has `world.json` (the full world: rooms, objectives, enemies, loot, code locks, system messages, palette,
lighting, music cues, cutscene panels), `report.md` and `maps/`. `render_preview.sh` renders the campus mirror export in
real Godot once no other Godot job is running. It refuses (exit 3) while Godot is busy.
