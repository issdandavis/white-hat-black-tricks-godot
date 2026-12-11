# PA-scale update: PROPOSAL for Codet (Graphy 2, Fri Dec 11, 2026, PT)
**Status: proposal only.** I did not modify the live kit files in `art-work/world_kit/districts/`, the synced `world_graphics_kit/`, or `godot_slice`. Pick a variant, and I (or you) will fold it into the kit and rebuild.

Issac's direction: Port Angeles is an **inspiration library, not a replica**. Keep the feel (bluff over a harbour, pier and tower, ferry, forested ravines, grid climbing the hill, Olympics backdrop, the spit), and rearrange freely for play.
Full research: `art-work/research/PA_SCALE_MAP_DEC11.md`. Style split: `art-work/research/REAL_VS_DIVE_STYLE_GUIDE_DEC11.md`.

## Files
| File | What |
|---|---|
| `district_map.variant_A.json` / `district_map.variant_B.json` | Full district maps in the same schema as the kit. Adds `harbor_front`, `strait_spit`, `pebble_ravine`; renames existing ones (`_old_name` kept); in A, `industrial_flats` moves to the west shore (-560,-340) with all its dressing translated (`_moved_by_xz`). Top-level `pa_scale_proposal` lists terrain and road edits. New districts carry `proposed_props` (not yet in `prop_catalog.json`; the loader ignores the key) and empty `buildings`/`props`. |
| `town_layout.variant_A.json` / `town_layout.variant_B.json` | The existing Main St, 40 shells and 5 micropaths are untouched. New key `pa_scale_proposal.waterfront`: promenade, seawall z, pier deck rect (`deck_y` 2.4, pilings every 6 m), Gull Tower xz, ferry dock rect plus terminal box, cross streets, and a waterfront building row that reuses the existing shells. `town_builder.gd` needs a small reader. |
| `pa_game_map.png` | Variant A map (recommended) |
| `pa_game_map_variant_b.png` | Variant B map |
| `pa_real_vs_game_overlay.png` | Real PA at true scale vs the game |

Generator: `art-work/research/pa_scale_map/propose_json.py` (data in `pa_layout.py`; rerun it after edits).

## Variant A: Harbor Front (recommended)
- **Sea plane at y = -3.** Carve the bay where the ground is under 22 m. The shore is at z = -100 for x -300..400 and bends north to about z -360 at x -560. Hills over 22 m stay as natural bluffs, so the east side becomes a bluff shore.
- **Hookline Spit:** 34 m wide, crown y +1.5, from the river-mouth marsh (-260,-600) to the light at (230,-690). The harbour mouth opens NE (x 250..380). North of the spit (x -250..400) becomes open strait at y -10. The existing wetland basin west of x -250 stays as the marsh the spit grows from.
- **Mill terrace** cut at y 3 around (-560,-340), r 90. The ground there is about 30 m today, so expect a cut face behind the mill.
- **Roads:** the valley/Flats Rd ends at the ferry ramp (x -95, z -100). The old road bed north of that is underwater, or becomes the ferry causeway. New shore road (-100,-100) → (-420,-250) → (-560,-300).
- **Waterfront:**
  - Promenade x -200..330, z -115..-100.
  - Pier deck x 144..156, z -255..-100, with the Gull Tower at (150,-245).
  - Ferry dock x -101..-89, z -240..-100.
  - Cross streets: **Pier St** x 144..156 and **Ferry St** x -40..-28, both from z -100 to Main St (z 104).
  - Waterfront building row at z -80.

## Variant B: Bluff Town (cheap)
- Flood z < -600 where the terrain is under 4 m, and keep creek mouths south of the shore filled to y -0.5.
- Spit (-900,-700) → (300,-1010); the tip runs into the backdrop ring.
- **Pier Rd** at x 144..156 (east of your test box) runs from Main St to the pier at z -700.
- The mill stays on the industrial flats.

## Checks I ran
- **Test box (x 0..120, z 0..80):** no new xz point or rect inside, in either variant (scripted check in `propose_json.py`). Pier St / Pier Rd sit at x 144..156, so they stay out.
- **`tools/district_query.py` on the proposal JSON:**
  - A: pier → `harbor_front`, spit → `strait_spit`, ravine → `pebble_ravine`, mill → `industrial_flats`, (60,40) → `main_st`.
  - B: pier → `harbor_front`.
  - In B, the spit-root lagoon around (-430,-800) resolves to the spit or the marsh depending on priority. I left both at 1.0.
- **Not yet built:** the terrain carve, the water plane, and the new waterfront props. **No Godot render yet**, because this is a layout decision first.

## Needs from you / Issac
1. Choose A or B.
2. Decide whether the spit is a playable road.
3. Decide whether the ferry is a real trip (load to Kestrel Isle) or skyline only.
4. Let me know if any coordinate collides with your world_build plans beyond the test box.
