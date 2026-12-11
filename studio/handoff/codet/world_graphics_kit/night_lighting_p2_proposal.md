# Night lighting proposal (Graphy 2, Dec 11 2026, pass 2): lamps by bulb, warm-white moon

Issac (Dec 11): "Night skylights like street lamps are kinda yellow, depends on the bulb. The moon is always a yellow to white."
This is a **proposal only**: nothing in `godot_slice/` or the world kit has been changed. The values below were tested on the four
leads' faces in the scratch copy (`/workspace/slice-skinfix-merge/tools/skinfix/shot.gd`, `NIGHT_P2`). See
`studio/handoff/gamer-grok/skin_mesh_movement_fix/previews/p2_night_lighting_compare.png`.

## Why
The current night setup uses a blue moon `Color(0.62, 0.68, 1.0)`, a blue ambient `(0.30, 0.33, 0.52)` and saturation 1.12.
Next to orange sodium light, that complementary blue makes the sodium-lit skin read as orange plastic. Real night
light is mostly warm: the bulbs are warm, and moonlight is reflected sunlight, slightly warm-white, that only looks blue in film grading.

## Values (Godot linear colours, already toned toward white: raw blackbody sRGB is far too saturated against a 6500 K white point)
| Light | Kelvin | Raw blackbody | Proposed game colour | Energy (Godot) | Where |
|---|---|---|---|---|---|
| High-pressure sodium street lamp | 2000–2200 K | `#FF8A1F` | `#FFA552` (`Color(1.0, 0.647, 0.322)`) | SpotLight 9–14, range 12–14 m, angle 50–55° | Older streets: Main St, Industrial Flats, Harbor End, alleys |
| LED street lamp | 3000–4000 K (use 3500 K) | `#FFC489` | `#FFDDB4` (`Color(1.0, 0.867, 0.706)`) | SpotLight 8–12, a slightly tighter cone (45°) | Newer streets: Campus Hill, the bus loop, parking lots, new crosswalks |
| Porch / house / window light | 2700 K | `#FFA957` | `#FFB86E` (`Color(1.0, 0.722, 0.431)`) | OmniLight 1.5–2.5, range 5–7 m; window emissives about 1.2 | Residential porches, house windows, shop doorways |
| Moon (DirectionalLight) | 4100–4500 K | `#FFD9B1` | `Color(1.0, 0.93, 0.82)` | 0.12–0.16 (low); shadows on, soft (blur 2) | Everywhere at night; moon-only areas (woods, ridge) |
| Night ambient | – | – | `Color(0.33, 0.33, 0.37)` | 0.5–0.6 | Neutral grey with a hint of night sky, not blue-violet |
| Night colour adjust | – | – | saturation 1.0 (was 1.12), exposure unchanged | – | – |
| Night sky dome | – | – | keep the dark navy top `(0.035, 0.045, 0.13)`; horizon slightly warmer `(0.20, 0.18, 0.24)` | – | The sky itself can stay dark blue; only the light that falls on things changes |

Mix rule: pick a bulb per street segment, not per lamp, so each street reads as one era. About 60% HPS / 40% LED
overall, with LED on campus and the newer blocks. Porches only on houses and shopfronts.

## Where it would go (for Gamer Grok / Codet)
- `godot_slice/scripts/art_direction.gd` `MOODS` night rows (0.0, 4.6, 21.7, 23.0): set the moon to `Color(1.0, 0.93, 0.82)` and `sun_e` to 0.14; set ambient to `Color(0.33, 0.33, 0.37)` with amb_e 0.55; set sat to 1.0.
- `godot_slice/scripts/day_night.gd` `SODIUM` → split into `const BULBS := {"hps": Color("#FFA552"), "led": Color("#FFDDB4"), "porch": Color("#FFB86E")}`. When the spot pool parks on a lamp head, it takes that head's bulb.
- `godot_slice/scripts/town_builder.gd:748–756` (lamp heads and fill omni) and `world_kit/scripts/town_builder.gd`: give each pole a `bulb` meta from its street (`districts/town_layout.json` streets get `"bulb": "hps" | "led"`). The bulb-core emissive takes the same colour.
- `art-work/world_kit/scripts/world_lighting.gd` SODIUM_NIGHT mood (line 109–116): moon `Color(0.55, 0.66, 0.92)` → `Color(1.0, 0.93, 0.82)` at 0.14, fog light `Color(0.10, 0.14, 0.20)` → `Color(0.13, 0.13, 0.15)`, and `SODIUM` → the `BULBS` table.

```gdscript
# drop-in constants (proposal)
const BULBS := {"hps": Color("#FFA552"), "led": Color("#FFDDB4"), "porch": Color("#FFB86E")}
const BULB_ENERGY := {"hps": 12.0, "led": 10.0, "porch": 2.0}
const MOON := Color(1.0, 0.93, 0.82)
const MOON_ENERGY := 0.14
const NIGHT_AMBIENT := Color(0.33, 0.33, 0.37)
const NIGHT_AMBIENT_ENERGY := 0.55
```
Skin (pass 2 skin shader) was checked under HPS, LED, porch and moon-only: tones stay distinct and natural under all four.
