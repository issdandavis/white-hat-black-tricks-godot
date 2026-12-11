# Shop-window interior cards (punch list #5)

Graphy 2, Fri Dec 4, 2026, evening PT. Four original 1024×512 painted cards to hang **0.6–1 m behind** the laundromat, cafe, arcade and noodle-bar panes, so the night windows are not flat glowing slabs.

| file | what's in it |
|---|---|
| `interior_laundromat_1024x512.png` | Row of washers (some tumbling colour), a folding table, a laundry basket, a sleepy attendant at the counter |
| `interior_cafe_1024x512.png` | Brick cafe, pendant lamps, espresso machine marked HEPHAESTUS (our own name), pastry case, empty late-night stools |
| `interior_arcade_1024x512.png` | Cabinets, a sci-fi "ROCKET" machine, a claw machine, a PLAYER ONE neon |
| `interior_noodle_1024x512.png` | Paper lanterns, an open kitchen with steaming pots, bowls and stools |

`INTERIORS_SHEET.png` is the four together. `INTERIORS_GODOT_CHECK_straight.png` and `_angled.png` are the scratch Godot 4.7.2 night check (cards on a 3.1 × 1.55 m quad, 0.8 m behind glass, shader below).

**Shader:** `interior_card.gdshader` (unshaded, already lit in the painting). Uniforms: `card`, `brightness` (dim at midday, raise at night), `tint`, `edge_dark` (falloff toward the frame), `parallax` (0 = off; 0.05–0.08 is a small shift against the view so the room has depth as you walk past), `flicker_amount` / `flicker_speed` (arcade or fluorescent shimmer).

Rebuild: `python3 src/interiors.py`. Scratch check: `src/props/interiors_check.gd`. Nothing was copied into `godot_slice`.


## Dec 5 update: amber window light (#21) and six Mill Square cards (#32)
- **Window glow `#FFCC85` → `#FFA45A`** (0.061 → 0.106 from route gold in OKLab). All four Cafe Row cards were re-rendered with a small colour pass at the end of `finish()` (`amber_shift` in `src/interiors.py`): lit cream-yellow pixels turn about 12° towards orange. Only warm bright pixels move. Before/after of the cafe card: lit-pixel mean (0.93, 0.76, 0.52) → (0.93, 0.70, 0.46). Please change `PAL.window_glow` to `#FFA45A` in `art_direction.gd` too (ART_DIRECTION §2 table is updated).
- **Six new cards for Old Mill Square**, 1024×512, same shader and same hanging rule (0.6–1 m behind the pane): `interior_library_1024x512.png` (shelves, banker's lamps), `interior_spins_…` (album wall, crates, turntable, soft-pink SPINS neon), `interior_diner_…` (Night Owl Diner: counter, stools, round clock, pie case, OPEN neon), `interior_bakery_…` (Harbor Bakery: tiles, bread shelves, pastry case), `interior_video_…` (the old video store: half-empty VHS shelves, the new VAPE + PHONE wall, faded VIDEO VAULT sign), `interior_lyric_…` (The Lyric lobby: red carpet, show posters, doors, popcorn machine, marquee bulbs). Sheet: `INTERIORS_SHEET_MILL_SQUARE.png`. Night checks: `INTERIORS_GODOT_CHECK_MILL_{straight,angled}.png` (all six on one row; in the straight shot they are small because the row is 26 m wide).
- Interior paint is deliberately more saturated than the exteriors (OKLab chroma up to about 0.16 against exterior bases under 0.105), per punch list #32.
- Rebuild: `python3 src/interiors.py && python3 src/interiors2.py`. Scratch check: `CARDS=library,spins,diner,bakery,video,lyric PREFIX=mill_ godot -s interiors_check.gd`.
- Mapping to the BUILDINGS list in `town_data.gd`: THE LYRIC → `lyric`, VAPE + PHONE (used to be VIDEO VAULT) → `video`, NIGHT OWL DINER → `diner`, SPINS records → `spins`, PUBLIC LIBRARY → `library`, HARBOR BAKERY → `bakery`.
