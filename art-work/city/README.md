# City textures for the fidelity push (Graphy 2, Fri Dec 4 2026, PT)
See `ART_DIRECTION.md` §12 for the look and `proposed_for_gamer_grok/fidelity_push/README.md` for how to use them.

| Folder | Use | Source |
|---|---|---|
| `textures_2k/asphalt_02/` | Dry road | Poly Haven "Asphalt 02" by Rob Tuytel, CC0 |
| `textures_2k/asphalt_02_wet/` | Rain road and `puddle_mask_2k.png` for `wet_road.gdshader` | Ours, made from asphalt_02 by `src/city/gen_city_textures.py` |
| `textures_2k/concrete_pavement/` | Sidewalk | Poly Haven "Concrete Pavement" by Charlotte Baglioni, CC0 |
| `textures_2k/red_brick_03/` | Brick shopfronts | Poly Haven "Red Brick 03" by Rob Tuytel, CC0 |
| `textures_2k/white_stucco_02/` | Painted stucco (tint it with the palette in the material) | Poly Haven "White Stucco 02" by Dimitrios Savva, CC0 |
| `textures_2k/painted_metal_shutter/` | Shop shutters and painted metal | Poly Haven "Painted Metal Shutter" by Dario Barresi, Rico Cilliers and Charlotte Baglioni, CC0 |
| `textures_2k/storefront_glass/` | Glass smudges and tint | Ours (procedural) |
| `decals/` | puddle, crack, grime (no graffiti), white and double-yellow road paint; `_albedo` RGBA, `_rough`, `_orm` | Ours (procedural) |

Each set has four maps: `diff` (albedo), `nor_gl` (normal, OpenGL style, which is what Godot wants), `rough` and `ao`.
