# Voice lines — White Hat, Black Tricks (Peyton pack)

Spoken NPC lines for the ElevenLabs pipeline on Issac's laptop: one JSON object per cached clip, plus a cast list.

## Files

- `lines.jsonl` — one object per line, keys `id`, `character`, `text` only.
- `cast.json` / `cast.md` — every character id used, with a one-line voice description (age, energy, accent hint, personality).
- `README.md` — this file.

## Counts (341 lines total)

| character | lines |
|---|---:|
| `jules` | 30 |
| `mara` | 20 |
| `izack` | 17 |
| `gus` | 21 |
| `theo` | 12 |
| `dean` | 10 |
| `tanner` | 10 |
| `pip` | 9 |
| `wren` | 28 |
| `bram` | 23 |
| `benji` | 11 |
| `nate` | 8 |
| `riley` | 8 |
| `tomas` | 10 |
| `frat_a` | 13 |
| `frat_b` | 10 |
| `icarus` | 9 |
| `desk` | 7 |
| `dot` | 5 |
| `ottilie` | 6 |
| `june` | 3 |
| `closer` | 5 |
| `nurse` | 5 |
| `student_a` | 14 |
| `student_b` | 12 |
| `neighbor` | 3 |
| `seneschal` | 14 |
| `wickrunner` | 6 |
| `plinth` | 6 |
| `kite` | 6 |
| **total** | **341** |

## How the files map to scenes

These are **new** spoken lines for the laptop ElevenLabs pipeline (one row per cached clip). They do **not** replace the already-scripted sheets in `docs/writing/11_vo_scripts_v2.md` and `docs/writing/20_voice_casting.md`. Do not rerecord those older ids from this pack; this pack uses a fresh `snake_case` id scheme (`jules_greet_01`, `snippet_bus_01a`, `seneschal_taunt_01`).

| Scene / use | Line id prefixes | Speakers |
|---|---|---|
| Campus greetings and short barks | `*_greet_*`, `*_bark_*`, `*_idle_*` | mains, staff, students |
| Kind / Cold / Rule-keeper / Rebel reactions | `*_kind_*`, `*_cold_*`, `*_rule_*`, `*_rebel_*` | mains, staff, townsfolk, Icarus, Wren |
| Morning class (Math ninety-eight, Rise-Step) | `izack_class_*`, `jules_class_*`, `snippet_math_*`, `student_a_class_01` | Izack, Jules, students |
| Afternoon ID choice (return, keep, or sell to Icarus House) | `jules_id_*`, `wren_id_*`, `desk_*`, `icarus_offer_*`, `icarus_sold_*`, `snippet_id_*` | Jules, Wren, Commons desk, Icarus sophomore |
| Morning-after hooks for the ID choice | `wren_morning_return_01`, `wren_id_kept_01`, `wren_id_sold_*`, `icarus_morning_01` | Wren, Icarus |
| Dive Lab practicum and Bram's supervised floor | `bram_practicum_*`, `bram_backup_*`, `bram_lock_*`, `bram_lobby_*`, `bram_floor_*`, `bram_energy_*` | Bram |
| Evening Dive: Lampwell Threshold (Aethermoor floor one, supervised) | `jules_dive_*`, `wren_party_*`, `seneschal_*`, `wickrunner_*`, `plinth_*`, `kite_*`, `bram_win_01`, `snippet_dive_*` | Jules, Wren (only if the I.D. was returned), Seneschal, enemies, Bram in the lobby |
| Last bus at twenty-three forty-five, Old Clinic, Harbor End the town | `gus_*`, `tomas_*`, `snippet_bus_*`, `snippet_clinic_*`, `snippet_night_*`, `jules_night_01` | Gus, Tomás, closer, nurse |
| Coal-chute frat beat (basement sneak-in) | `frat_a_*`, `frat_b_*`, `snippet_chute_*` | frat guys |
| Cafe, landing, porch, laundry, bakery | `mara_*`, `benji_*`, `theo_*`, `pip_*`, `dot_*`, `june_*`, `ottilie_*`, `snippet_cafe_*`, `snippet_landing_*`, `snippet_porch_*`, `snippet_laundry_*` | cafe, landing, Harbor End porches |
| Name-Log people (thin in earlier drafts) | `nate_*`, `riley_*`, `tomas_*` | Nate Briggs, Riley Cho, Tomás Reyes |

**Day 2 Dive, naming (final):** Floor one is **Lampwell Threshold** in **Aethermoor**. Enemies are the **Wickrunner**, **Plinth Guard**, and **Banner Kite**. The mini-boss is the **Lampwell Seneschal**. Aethermoor as a whole needs the **Full Diver** license (six credits). On Day 2 the Threshold is **Bram's supervised floor** and does **not** unlock the rest of Aethermoor; Bram stays in the lobby, watches the clock, and teases the locked halls.

**Retired names (do not use):** Tideglass Keep, The Saltgate, Bailiff Gleam. Validation rejects those strings in `lines.jsonl`, including ids.

**Town canon:** the last bus leaves Cafe Row at twenty-three forty-five. The empty stop is **Old Clinic**. **Harbor End is the town**, not the stop. Nate Briggs, not Marcus Webb. Riley Cho, not Dev 3B.

Sources: `audio-work/research/voice_line_sources_peyton.md`, `docs/writing/20_voice_casting.md` (ids and voice notes only), and Graphy 2's `art-work/proposed_for_gamer_grok/core_loop_visuals/CORE_LOOP_VISUAL_NOTES.md` (ashlar, bronze, electrum, lamp-well). Issac's books were not used.
