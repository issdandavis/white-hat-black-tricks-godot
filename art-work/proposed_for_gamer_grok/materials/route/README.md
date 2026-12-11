# Route-colour materials (punch list #20) for Gamer Grok

Rule (Mirror's Edge, ART_DIRECTION §16.2): **if you can ride it, climb it or use it, it is coral `#FF3D6B` or gold `#FFCC40`. Neon pink is for signs and night glow only, and it is toned down.**
Preview (mock of the Laundromat stair, a ledge, a door and a shop sign, your AgX + grade LUT, day and night): `ROUTE_MATERIALS_PREVIEW.png`.

Drop this folder in at `res://assets/materials/route/` (the `.tres` files load their PNGs from that path; change the prefix in the files if you use another one). All are `StandardMaterial3D`.

| File | Use it for | Colour | Notes |
|---|---|---|---|
| `route_rail_coral.tres` | every handrail, grind rail, climb rail, the cafe railing | coral | small emission 0.35 so it stays coral (not crimson) after AgX and shade. **Not** the 1.2 neon emission the stair rails have now |
| `route_ledge_gold.tres` | ends and top corners of ledges, rideable edges, hero trim | gold | emission 0.06 |
| `route_door_gold.tres` + `route_door_frame_coral.tres` | any door the player can use (3A stairwell door, shop doors that open) | gold leaf, coral frame | |
| `route_stair_nosing_gold.tres` (+ `stair_nosing_gold.png`) | a thin quad (about 0.16 m deep) on the front edge of each tread | gold | alpha-blended painted strip with scuffs and two dark lines; `uv1_scale.x = 6` tiles it along the tread |
| `route_strip_coral.tres`, `route_strip_gold.tres` (+ PNGs) | painted lines on ledge tops or rail bases (decal quads or thin boxes) | coral / gold | tiled 4× along length |
| `laundromat_stair_slab_calm.tres` | the Laundromat stair slab and landing | warm concrete `#D9D6CF` | the slab stops shouting; the gold nosing strips and the coral rail say "climb here" |
| `sign_neon_soft.tres` | the **SPINS records** sign and any pink shop neon (bakery, fuel, kayaks...) | soft pink `#D96FA6`, emission 0.6 | chroma 0.146 vs coral 0.228 and the old neon pink 0.252, so coral and gold are the loudest things on the street |

## Exact swaps in `world_builder.gd` (your file; line numbers as of Dec 5)
- ~L209 stair slab `Color(0.95, 0.75, 0.3)` → `laundromat_stair_slab_calm`; add 12 nosing quads at the tread edges with `route_stair_nosing_gold` (the existing 12 "painted step stripes" in `C_TRIM` can stay under them or go).
- ~L211 and ~L213 rails `NEON_PINK, emission 1.2` → `route_rail_coral`.
- ~L212 landing `Color(0.95, 0.75, 0.3)` → `laundromat_stair_slab_calm`.
- ~L215 door `Color(0.35, 0.3, 0.6)` → `route_door_frame_coral`; ~L216 inner door `Color(0.95, 0.75, 0.3)` → `route_door_gold`.
- Ledge ends: add a `route_ledge_gold` cap box (0.5 m) to each end of rideable ledges (see `town_data.gd` ledges/retaining walls); in the mock the cap is 0.5 × 0.55 × 0.5 m.
- `town_data.gd` BUILDINGS: the sign colour `"#ff40bf"` on "SPINS records" (and the other `#ff40bf` shop signs) → `#D96FA6`, and the neon material emission 1.2 → 0.6. Keep `#FF40BF` only for the night neon accents you want to be loud.
- Aim 2–6 % coral+gold of a day street frame; check with `art-work/research/screenshot_check.py`. I did not run it on game frames (engine side).

## Honest gaps
- Tested on a mock, not in the live town. In the mock the coral reads well at noon; at night the rail goes a deeper rose, as it should.
- The nosing strip is thin; on a real stair at gameplay-camera distance it will read as a gold line, not a block. If you want it louder, widen it to 0.22 m.
- No dedicated ledge-top texture: ledges use the solid gold cap plus the optional strip.
