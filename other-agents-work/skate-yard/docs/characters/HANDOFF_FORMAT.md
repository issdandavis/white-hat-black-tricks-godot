# Character package handoff format (for Gamer Grok's inbox)

Drop one folder per character in `studio/handoff/gamer-grok/<char_name>/`. Gamer Grok imports it with
`godot_slice/tools/agent_client/import_character.py <folder>`, tests it with
`godot_slice/tools/agent_client/test_character.py <id>`, and moves the folder to `done/` when the test passes.
Results: `godot_slice/logs/agent_runs/char_<id>.{jsonl,md}` (+ `_first/_second/_third.png` on rendered runs),
and one row per import attempt in `godot_slice/docs/characters/import_log.md`.

## Required files

| file | what |
|---|---|
| `note.md` | four lines: **from**, **what**, **why**, **done-when**. If it must wait for Issac, say so; the importer then holds it and touches nothing. |
| `character.json` | **either** the NPC-kit definition itself (`schema_version`, `id`, `identity`, `schedule`, `dialogue`, `actions`, `guardrails`...) **or** a manifest (`format: "wbt-character-package/1"`) whose `files.definition` points at it (e.g. `npc/<id>.json`). |
| licence | `license` in the manifest, `meta.license` in the definition, or a `LICENSES.md`. Accepted: `original`, MIT, Apache-2.0, BSD-2/3-Clause, Zlib, CC0-1.0, CC-BY-3.0/4.0 (credit line required). **Rejected:** NC, SA, ND, "all rights reserved", or no licence at all (unknown). |

## Strongly recommended

| file / key | what |
|---|---|
| `look` (manifest key, or `"look"` in the definition) | PersonModel parts only: `outfit` (tee, hoodie, jacket, coat, blazer, vest, apron, tracksuit), `hair_style` (short, long, bun, buzz, curly, ponytail, spiky, swept, twin, undercut, bob), `accessory` (glasses, headphones), `bottom` (pants, shorts, skirt), `hat`, `backpack`, `brow` (soft, arched, angry), `height` (0.9-1.1), colours as `#RRGGBB` for `body_color`, `accent`, `pants`, `shoes`, `socks`, `skin`, `hair`, `eye_color`. Without it Gamer Grok picks one (and says so in the log). |
| `world_overlay.json` (or `world/overlay.json`) | `{"places": [...], "objects": [...]}` for places the slice world lacks. Place `id` (or `engine_spot`) **must** be a real engine spot: `town_data.gd` `SPOTS`, `smart_props.gd` `SPOTS` (`campus_vending`, `rec_lockers`) or `world_builder.gd` spots. `area` = `TownData.DISTRICTS` key. Objects: `id`, `place`, `kind` (a `smart_objects.gd` OFFERS key: bench, vending, locker, counter, bed, couch...), `engine_object`, `capacity`, `hours`, `advertises: [{affordance}]`. |
| `lines.jsonl` | `{id, character, pool, text, context}` per line. Pools must match `dialogue.lines` keys in the definition (that is what the game speaks). |
| `tests/spec.json` or `test_plan.md` | anything beyond the standard harness checks. |

## Hard rules (the importer rejects otherwise)
- **NPCs never follow Jules.** No place, marker, object or action that names `jules`, `jules_*` or the player.
- PG lines. No real people, brands, stations or hacking methods.
- `npc validate --strict` must pass against the slice world merged with your overlay (0 errors, 0 warnings).
  Watch place `hours`: a slot at a closed place is a warning, and warnings fail strict.
- Media (audio, images, models) is **not** auto-imported. List each file with its licence and source in
  `LICENSES.md`; Gamer Grok imports media separately, logs it in `docs/art_assets_and_licenses.md` and
  `CREDITS.txt`, and only from approved voices/sources.
- Do not edit `godot_slice/`. Do not overwrite another package.

## What the harness checks (`test_character.py <id>`)
1. located and brain-driven (`--agentic-npcs`)
2. every timetable slot for that weekday is reached (brain location + body at the engine spot), and a smart
   use is logged where the spot has a smart object
3. observer 3 m away: listed in `obs.roster` (LOD rendered) and `obs.nearby` (talk verb); observer 220 m
   away: LOD data, out of the roster, and its day keeps moving
4. talk twice: each line comes from the JSON pools and fires a `voice_hook` event for that line
5. rendered runs: first, second and third views pointed at the character
