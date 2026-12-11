# Lampwell Threshold kit, Dive enemies, Jules meter clips and wear masks: README for Gamer Grok

All of this is in `art-work/` (staging). **Nothing was written to `godot_slice`.** Copy what you want. Everything is in metres, +Y up, glTF faces +Z (Godot import is default `Y-up`; enemies face +Z, Jules faces +Z after import).
Verified in `/workspace/jules-godot-check/` with Forward+ (llvpipe on the box, so only look, not frame times). Target: GTX 1660 Ti 6 GB.

## 1. Lampwell kit (`dive/lampwell/*.glb`, grid 4 m, origin at floor level, pieces sit on the grid)
| Piece | Size | Tris LOD0 / LOD1 |
|---|---|---|
| `lw_paving_4x4` | 4 x 4 m cell, 0.25 thick | 432 / 12 |
| `lw_wall_4m` | 4 m wide x 4 m tall x 0.95 deep | 864 / 36 |
| `lw_column_8_5m` | 8.5 m, bronze base ring | 6,240 / 480 |
| `lw_beam_8m` | 8 m architrave, columns at 8 m spacing | 756 / 24 |
| `lw_lamp_bowl` | tripod bowl, ~1.75 m, **add an OmniLight3D at +1.75 m** | 1,704 / 164 |
| `lw_threshold_arch` | entry arch | 3,432 / 232 |
| `lw_lampwell_16m` | **16 m lamp-well** (r 8.0 hole) in a 24 x 24 m paving surround (6 x 6 cells) | 16,822 / 890 (+ water 126 / 38) |
| `lw_court_edge_4m` | court rim piece, sheer drop to fog | 972 / 60 |
| `lw_channel_4m` | dry stepped channel, celadon vein (4 m long along local Y, rotate 90 deg to run along X) | 648 / 60 |
| `lw_banner` | linen banner, hang at y = 9 | 588 / 36 |
Full table: `dive/lampwell/kit_stats.json`. Each glb = root node `<piece>` with children `<piece>_LOD0`, `<piece>_LOD1`, collision children `*-colonly` (box) and the lamp-well's water `<piece>_water_LOD0/1`.

**Import**: the `-colonly` suffix gives a Godot static body automatically. Switch LODs with visibility ranges (see `court()` in `/workspace/jules-godot-check/lampwell_preview.gd`): LOD0 `visibility_range_end = 32` (columns/beams 40, lamp-well 70), margin 4, fade SELF; LOD1 `visibility_range_begin` = same value. **Water**: assign `shaders/lampwell_water.gdshader` as `material_override` on the `*_water_*` meshes. **Sky**: `shaders/lampwell_sky.gdshader` on a `Sky`. **Lights**: one `OmniLight3D` per lamp bowl (range 7, energy 1.6, `#F0E2B0`), shadow off. Environment values (false sun `#F0E2B0` energy 1.15 at azimuth 210 / elev 28, ambient `#5E7A7C` 0.35, AgX exposure 0.85, depth fog 18-70 m `#1A3C40`) are in `lampwell_preview.gd env_setup()`.
**Assembly reference** (80 m court): `court()` in the same script reproduces the preview.
**Textures**: 2K embedded in each glb (CC0 Poly Haven scans re-toned to our palette + procedural bronze, electrum, linen). Matching **1K** files in `dive/lampwell/textures/` (`*_1k.jpg`) for Medium/Low. Because every glb embeds its own copy, extract and share the materials when you build the scene (import glb as scene with `Extract materials`), or the VRAM will duplicate. ORM = AO (R) / roughness (G) / metal (B).
Previews: `dive/lampwell/previews/` (court shots, per-piece shots, LOD0-vs-LOD1).

## 2. Enemies (`dive/enemies/*.glb`, rigged, 30 fps, +Z forward, origin at feet, Banner Kite origin = body centre)
| Enemy | Size | Tris | Bones |
|---|---|---|---|
| `wickrunner` | 0.65 m | 1,948 | 9 |
| `plinth_guard` | 2.25 m (1.1 m at shield) | 3,376 | 12 |
| `banner_kite` | 1.5 m wingspan, 2.2 m tail | 536 | 10 |
| `seneschal` | 3.2 m | 5,132 | 15 |

**Clips** (Godot names are prefixed with the enemy name; loops are `idle` and `move`): see `dive/enemies/enemy_stats.json` for frames and seconds.
- `wickrunner_`: idle 2.0 s loop, move 0.53 s loop, **tell 0.47 s**, attack 0.5, hit 0.3, stumble 1.0, defeat 1.2
- `plinth_guard_`: idle 2.4 loop, move 1.2 loop, **tell 0.6** (gold ring grows on the shield), attack 0.6, hit 0.37, stagger 1.5, defeat 1.4 (plinth base stays)
- `banner_kite_`: idle 1.6 loop, move 1.07 loop, **tell 0.5** (celadon ribbon draws the stoop path, 35 deg down, 4 m), attack 0.6, hit 0.33, defeat 1.6 (spiral fall 2.5 m, then de-res)
- `seneschal_`: idle 2.4 loop, move 1.47 loop, **tell_sweep 0.5**, attack_sweep 0.8, **tell_call 0.6**, call 1.03, hit 0.4, stagger 2.0, defeat 1.6
Godot imports every glTF animation with loop off. **Set loop on `*_idle` and `*_move` yourself.**

**Tells are geometry, not materials.** Tell markers (flame, ring, ribbon, arcs) are built at 1/100 size and scaled up by their bone in the tell clip, so they are invisible at rest and **you must play the clip** (do not freeze on frame 0). `defeat` = shrink / de-res; spawn warm spark particles and a small "pop" at the bone origin yourself. Colours are baked, no material animation needed.
Enemies share textures with the kit (`dive/enemies/textures/`). Previews: `dive/enemies/previews/*_contact_sheet.png` and `en_lineup_with_jules.png` (scale next to Jules).

## 3. Jules meter pose clips (`characters/3d/jules.glb`)
Clips `jules_meter_neutral`, `jules_meter_kind`, `jules_meter_cold`, `jules_meter_rule`, `jules_meter_rebel` (2 frames each). Layer with `AnimationNodeAdd2`: `base (idle/walk blend)` -> Add2(`kind` or `cold`, amount `|kind_cold|/3`) -> Add2(`rule` or `rebel`, amount `|rule_rebel|/3`). Only spine_01-03, neck_01, head, clavicle_l/r are keyed, unkeyed bones stay at rest (filter them if you like). The graph is in `/workspace/jules-godot-check/meter_check.gd`. Degrees: `proposed_for_gamer_grok/core_loop_visuals/CORE_LOOP_VISUAL_NOTES.md` section 1.1 "As built". Preview: `core_loop_visuals/previews/godot_forwardplus_meter_poses.png`.
jules.glb was re-exported: 61,066 tris unchanged, 36 MB. Backup of the old files: `characters/3d/backups/before_meter_poses_dec5/`. The exporter still aborts on a missing texture.

## 4. Wear masks
`characters/3d/textures/wear/` + `WEAR_SHADER_NOTE.md` (channels, params, shader sketch, and the toggles the textures cannot do: zip height, cuff roll, bead, lace, pack, brim). Preview: `characters/3d/textures/wear/wear_masks_preview.png`.

## Budgets
Whole court in the preview: ~600 mesh instances, LOD1 beyond 32-40 m. Pieces are 0.4k-17k tris at LOD0 (the lamp-well is the heaviest single piece, 17k, one per floor). Enemies are 0.5k-5k tris with 9-15 bones. For Medium/Low switch to the `_1k` textures and drop shadow distance to 60 m.

## Known gaps
No cloth sim (banners / kite ribbon are bone-driven). Tells and de-res sparks need game-side particles. Wear toggles (zip, cuffs, bead, lace, pack, brim) are not built. The Kind pose is subtle. Textures are embedded per glb. Lamp-well water needs `lampwell_water.gdshader` assigned in-game (the glb water surface is a plain mesh).
Preview and check scripts are in `src/godot_previews/` (copy into a Godot project that has `dive/` and `jules.glb` to re-render).
