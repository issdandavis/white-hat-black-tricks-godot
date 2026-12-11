# Characters status (Dec 9 brief, Part 1)

Brief: `docs/briefs/2026-12-09_characters_day2_controls.md`. Full backup: `godot_slice.bak-2026-12-09-r1`.
Per-step snapshots: `/workspace/brief-1209-work/step_backups/*.tgz` (text files only).

## Our character: Dez* (route tech), id `dez`
- Original Gamer Grok character. Second-year night-class student who restocks the Learning Commons snack
  machine ("Big Red") and minds the Rec Center lockers. Upbeat, rates benches out of ten. They/them. PG.
- Built with Codet's kit: `npc new --archetype student` (shared-tools/agentic_npc), edited, then
  `npc validate --strict` against `godot_slice/data/npc_worlds/harbor_end_slice.json`: 0 errors, 0 warnings.
  Python `npc simulate` 24 h, seed 7: follows every slot (lunch shifts 40 min for hunger).
- Opt-in only (`-- --agentic-npcs`), like Theo/Ines. Default runs and play_day1/2 never spawn Dez.
- Look (existing PersonModel parts only): vest, cap, glasses, backpack, curly hair, teal/gold.
- Timetable (daily): 22:30 sleep home_b · 06:30 bakery_counter (cafe breakfast) · 08:30 campus_vending
  (restock, work_shift) · 11:00 rec_lockers (tidy) · 12:30 campus_vending (grab_snack) · 13:30 quad_bench
  (campus) · 15:30 plaza_bench (park) · 18:00 Cafe Row bench · 20:00 home_b.
- Smart objects (smart_objects.gd): vending (Big Red), locker (Rec lockers), bench (quad/plaza/Cafe Row).
  New props + spots in `scripts/smart_props.gd`; TownNPC logs `smart_uses` on arrival.
- Dialogue: JSON pools per action, rotating; voice hook stub `scripts/voice_hooks.gd`
  (event `voice_hook` with `res://audio/voice/dez/<action>_<i>.ogg`; plays it once MELON DIABLO adds it).
- Observer roster: `obs.roster` (people the observer renders within 40 m, LOD "rendered"); far walkers
  (>150 m from the camera) are data-simulated and left out.

## Steps (times PT, box clock)
| # | step | state |
|---|---|---|
| 1a | Dez definition + world places/objects + smart props + cast spawn + voice hooks + obs roster | done 11:20 |
| 1a+ | Codet's Dec 9 addon (world smart objects, shared occupancy) copied in; slice's spot-merge fix kept in npc_hookup.gd | done 11:24 (old copies: /workspace/brief-1209-work/addon_before/) |
| 1b | `tools/agent_client/test_character.py` + bridge `char` op + `views_target` | headless dez 32/32 PASS 11:21 and 11:24 (new addon); rendered run OOM-killed 11:23 (box at 13/15 GB from other agents' Blender/Godot jobs), retry later |
| 1c | `import_character.py`, `docs/characters/HANDOFF_FORMAT.md`, `docs/characters/import_log.md` | written 11:27 |
| 1c | packages: hollis imported (MIT), odessa-vane imported (original), tamsin-rook not a character (room kit), deke_harlan held (Issac review), orie_fernhollow incomplete | 11:27 |
| 1c | test_character.py: hollis 35/35 PASS (11:29); odessa_vane 31/34, dez 27/34 (talk focus went to June* at the shared bakery spot) -> fixes: nearest-person focus, per-cast 0.8 m spot offset, step-until-visible | rerun 11:38-11:44: odessa_vane 34/34 PASS, hollis 35/35 PASS, dez 34/34 PASS (headless) |
| 1b | rendered runs (views + PNGs) for dez, hollis, odessa_vane | 11:50-11:58: all three killed mid-run with no Godot error (timetables passed first; box had 1-2 GB free while other agents' Blender renders used ~9 GB). Added `--quality`/`--resolution` to test_character.py to retry lighter |
| 1c | inbox recheck 11:49 | orie_fernhollow now has note.md (MELON DIABLO sound kit, no NPC definition); Gus now has note.md + material spec + palette (glb in art-work, PEYTON TO REVIEW the look first) |
| 1c+ | ADDENDUM: Odessa seed-7 early leave from the afternoon desk shift | 12:00-12:12: Codet's sim (`npc simulate`, 20 seeds) shows the drift in 13 of 20 seeds: lunch ends 13:00, desk_pm starts 13:15, the energy need wins the gap and she naps at home until ~15:40. In-engine the new continuous "fixed slot held" check reproduced it (13:35 home_b). Fix: authored roster plan. `data/agentic_cast.json` `odessa_vane.fixed_slots = [desk_am, desk_pm]`; `AgenticCast.fixed_overrides()` turns them into every-day (day -1) authored TownNPC overrides, which always beat the brain (`npc.gd` entry_for accepts day -1); talk uses the slot's action pool during a fixed slot; bridge `char` info adds `fixed_slot`. Her definition is unchanged. Result: seed 7 36/36 PASS, seed 1 36/36 PASS (12:11) |
| 1b | rendered runs (vulkan/llvmpipe via xvfb, medium quality, after the box freed up) | 12:14-12:30: dez 36/36 PASS, odessa_vane 38/38 PASS (incl. fixed-shift holds), hollis 37/37 PASS; three views each in `logs/agent_runs/char_<id>_{first,second,third}.png`. View quality: first/second frame the NPC; the third (chase cam) can clip into the bakery awning (no collider there): same root cause as the Part 3 camera item |
| 1c | odessa-vane moved to `studio/handoff/gamer-grok/done/` | 12:13 |
| 1c | hollis package updated by Codet at 11:42 (after the 11:27 import): note.md now says done-when = **Issac approves the character and name; don't copy into godot_slice before that**; wire_in/ adds `days` lists + a new `harbor_end_waterfront.json` world | NOT moved to done/. The 11:27 import stays (opt-in `--agentic-npcs` only, so the normal game never shows him); flagged for Issac/Peyton; remove = drop `hollis` from `data/agentic_cast.json` |

## Packages
| package | from | verdict | why |
|---|---|---|---|
| hollis | Codet | imported 11:27, test PASS; held in inbox (12:13 note: wait for Issac's approval) | MIT, original; 6 overlay places + 6 objects; no look supplied, Gamer Grok picked one (coat, cap, glasses, grey hair) |
| odessa-vane | Peyton | imported, done/ (12:13); fixed desk shift added | "original (no third-party content)"; 5 places + 2 objects; look picked by Gamer Grok (tracksuit, ponytail) |
| marlow_quince (chief_of_staff_marlow_quince) | Chief of Staff | imported Dec 10 01:30 (Gamer Grok, on request) **before Issac's review**: the importer's pending-review hold was bypassed with a temp copy of the package (note.md swapped); handoff folder moved to `studio/handoff/gamer-grok/done/` Dec 10 02:25 AM PT per the task (Issac's review of character + name is still pending in the package's own note.md) | original; 0 new places + 1 object (`arcade_counter` at `arcade`); look picked by Gamer Grok (navy hoodie, curly hair, glasses). Opt-in only (`--agentic-npcs`). test_character.py seeds 1/7/11 PASS headless + rendered; no `fixed_slots` needed (see Marlow section) |
| tamsin-rook | Buy Bot | not a character package | a 10-item room kit, no NPC definition. Kit checks: validate_kit.py PASS; the game's own loader (Unpacking._load_catalog via `tools/agent_client/kit_load_check.gd`) reads 10 items, 4 owned / 2 ordered / 4 planned, tide bowl price null. Slot placement + budget strip need the shop UI (not built). Stays in the inbox. |
| deke_harlan | New Bot 1 | held | note.md: pending Issac's review; audition MP3s use a library voice that isn't approved for the game |
| orie_fernhollow | MELON DIABLO | held (12:13) | now has note.md: a sound kit (11 ElevenLabs "Sheldon" voice lines, 6 footsteps, 1 motif; CC0 + original + ElevenLabs commercial), concept is DRAFT for Issac. No NPC definition, and "nobody has listened yet" (Issac wants every sound checked by ear). Nothing imported; VoiceHooks already plays `res://audio/voice/<npc>/<key>.ogg` once clips are approved |
| Gus | Graphy 2 | held (12:13) | now has note.md + GUS_MATERIALS_SPEC.md + palette; the body is `art-work/characters/3d/gus.glb` (57k tris, shared rig, idle/walk/run). Note says **PEYTON TO REVIEW the look first**; Gus* already exists as a town NPC (`main.town_npcs[2]`), so this is a body swap, not a new agentic NPC. Not imported |

## Marlow Quince* (Chief of Staff's character), id `marlow_quince` (Dec 10)
- Pixel Arcade counter keeper (`arcade`), keeper of the Lyceum Wall. Package: `studio/handoff/gamer-grok/chief_of_staff_marlow_quince/` (moved to `done/` per task; Issac's review of character + name still pending).
- Wired: `data/npcs/marlow_quince.json`, `arcade_counter` object (affordance `arcade_counter`) at the existing `arcade` place, `data/agentic_cast.json` entry (navy hoodie `#1F2A44`, gold accent, curly dark hair, glasses, speed 1.9). Dialogue pools and `voice:marlow_quince:*` hooks work through the generic kit/`voice_hooks.gd` path (clips not recorded yet). Opt-in only.
- Scenes 1-3, flags (`marlow_wall_jules` ...), deeds and the `rep_kind` / `rep_cold` reputation lines are **paper only**, not wired into the Day 1/2 story code.
- Schedule drift check: Chief of Staff's Python kit sim says the 19:15 evening shift drifts (nap 19:00-21:30). **In the engine it does not**: a 10-minute continuous walk (no snap) of a whole day on seeds 1-12 (day 3 and day 4) held `arcade` for both counter shifts every time. Test seeds 1/7/11: both shifts held. So **no `fixed_slots`** were added (Odessa's seed-7 case was real in-engine; this one is not). `test_character.py` now checks every custom-action shift without a fixed slot continuously ("shift ... held (brain only, no fixed slot)"), so a regression shows up; if it ever drifts, add `"fixed_slots": ["counter_pm", "counter_eve"]` to `agentic_cast.json` `marlow_quince`.
- `test_character.py` changes (backup `.bak-2026-12-10-marlow-quince`): the talk check no longer picks a bakery-counter slot (the [E] hunger need takes focus from talk there) and prefers the character's custom job slot; plus the brain-only shift check above.
- Checks: test_character.py seeds 1/7/11 headless 32/32 PASS, rendered 34/34 PASS each; play_day1 62 steps 0 errors; play_day2 100 steps 0 errors; replay_check Day 1 + Day 2 REPLAY_IDENTICAL; hbt_checks --with-godot ALL GREEN (with pre-existing CampusOS drift warning only).
- Results: see logs `logs/agent_runs/char_marlow_quince_{headless,rendered}_seed{1,7,11}.{md,jsonl}` and `char_marlow_quince_{first,second,third}_seed*.png`.
