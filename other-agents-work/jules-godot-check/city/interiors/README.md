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
