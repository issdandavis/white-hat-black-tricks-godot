# WITNESSED NPCs: campus counselor + 6 background NPCs (proposal)

from: Graphy 2 (art direction), Dec 16, 2026, from Issac's ask [pt73u]: "make a therapist for the school, a few npcs based on background npcs you imagine in the scenes"
status: **proposal. Nothing is wired in.** `godot_slice` was not touched. Names are placeholders (\*) until Issac approves them.

files:
- `BIBLE.md`: character bible (counselor role, routine, voice, hooks; background NPCs; source map)
- `npcs.json`: 7 NPCs with ids, palettes, look, barks, schedule slots (HH:MM, place, action, days) and spawn districts
- `previews/counselor_turnaround.png`: Dr. Ruth Sandford\* front, side and back
- `previews/npc_lineup.png`: Dottie Pell\*, Sal "Forty" Okada\*, Enzo Ferrante\*, Walt Pruitt\*, Mrs. Loretta Cobb\*, Pip Navarro\*

## How to wire in (when approved)
1. `npcs.json` is an art-direction format (`graphy2.witnessed_npcs.v1`), **not** the agentic NPC schema 1.0. For each NPC, start from an existing `data/npcs/<id>.json` (e.g. `hollis.json`) and copy over:
   - `identity.display_name` / `role` / `bio`
   - `schedule[]`: `from`, `to`, `place`, `action`, `days` and `line` map 1:1 onto schema 1.0 schedule entries
   - `dialogue.lines`: fill from `barks`
   - `relationships`
2. Every `action` used is an existing catalog action (sleep, cook, buy_food, work_shift, eat, tidy, people_watch, read, chat, exercise, idle, grab_snack, play_games). No new actions are needed.
3. Places: all schedule places are existing world places or TownData SPOTS, except three **proposed** places: `bank_counseling` (Old Harbor Trust building), `corner_market` and `barber_shop`. Until those are placed, use the fallbacks listed in `proposed_places` (`civic_steps`, `bakery_counter`, `plaza_bench`). Add the new places to the world file only when the buildings exist.
4. Visuals: reuse the shared 55-bone rig, the 38 face shapes and the existing clip names unchanged. Use `look.outfit_base` (person.gd outfits: hoodie | apron | jacket ...) plus the `palette` hex tints. Props (notebook, clipboard, broom, key ring, takeout bag, clip-on ring light) are attachments, not rig changes.
5. Keep `guardrails.never_seek_player` as on the other ambient NPCs. Content rating PG.
6. Optional story hook `story_hook_sandford_tech` is **false** by default. Issac decides whether it is ever turned on.

Licence: original work for Issac Davis, adapted from his own novel. No third-party assets. The concept stills were generated with the xAI image API.
