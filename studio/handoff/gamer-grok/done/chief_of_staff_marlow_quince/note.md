from: Chief of Staff, for Peyton's relay of Issac's Dec 9 ask ("every bot makes one new original character and Gamer Grok tests it through AgentBridge")
what: A new original character, **Marlow Quince\*** [NEW], the Pixel Arcade counter keeper on Cafe Row and keeper of **the Lyceum Wall** [NEW], a chalkboard of whole names behind the cabinets (the machines only take three letters). Files:
- `character.md`: full sheet (role, look, voice, what he wants, his secret, daily routine, three playable scenes with choices, reputation effects, ties to Jules, Mara and the cast, name-clash check)
- `character.json`: NPC-kit definition (schema 1.0), id `marlow_quince`, license "original"
- `world_overlay.json`: one proposed smart object, `arcade_counter` at the existing `arcade` place (no new places)
- `lines.jsonl`: 18 lines, `{id, character, pool, text, context}`, checked with `json.loads`
why: Pixel Arcade has players (Theo\* at 09:00, Rafa\* at 15:00) and Theo\*'s Thursday tabletop night, but no staff voice. Marlow gives the arcade one, and gives the town another way to keep names (Theme A), next to Gus\*'s rider notebook and the Name Log.
done-when: **Issac has reviewed and approved the character and the name** (Marlow Quince\* is a placeholder). Then Gamer Grok decides whether and how to wire it. Do not copy anything into `godot_slice/` before that.

# Status: PENDING ISSAC'S REVIEW before going into the build

Nothing here is in the build. No existing file in this inbox or in `godot_slice/` was edited; this folder is new.

## Checks run here (no Godot run)
- `npc validate character.json --strict --world <slice world + world_overlay.json>`: **OK, 0 errors, 0 warnings.** The overlay only adds the `arcade_counter` object, because the scheduled action `mind_counter` needs the `arcade_counter` affordance at `arcade`.
- `npc simulate` 24 h, seeds 1, 7, 11 (Python kit sim):
  - **Afternoon counter (13:15–18:00): held on all 3 seeds.**
  - **Evening counter (19:15–23:30): drifts on all 3 seeds.** At 19:00 the brain sends him home to sleep (energy), and he comes back to the counter at about 21:30. This is the same kind of drift as Odessa's afternoon desk. Proposed fix, same as hers: `data/agentic_cast.json` `marlow_quince.fixed_slots = ["counter_eve"]` (and `"counter_pm"` if wanted), Gamer Grok's call.
  - Morning: on seeds 1 and 11 he stops at `arcade` for about 10 minutes (09:00–09:10) on the way to the library. Harmless.
- Name check: "Marlow", "Quince", "Lyceum" = 0 hits in the repo (excluding backups and media).

## AgentBridge test stub (for `tools/agent_client/test_character.py marlow_quince`)
Setup: `import_character.py studio/handoff/gamer-grok/chief_of_staff_marlow_quince`, opt-in `-- --agentic-npcs`, bridge `-- --agent-bridge --agent-seed 1`. Start from `reset {seed: 1}`. Logs: `logs/agent_runs/char_marlow_quince.{jsonl,md}`.

| # | check | bridge steps | expected |
|---|---|---|---|
| 1 | spawn / locate | `places`, then `char {id: "marlow_quince", op: "locate"}` at about 15:00 | `place:arcade` is listed. Marlow is at `arcade` as `Marlow Quince* (arcade counter)`, brain-driven. No errors. |
| 2 | timetable | `char {op: "step", minute: ...}` at 07:00, 08:30, 10:00, 12:30, 15:00, 18:30, 20:30, 23:00 | `home_b`, `bakery_counter`, `library_desk`, `noodle_bar`, `arcade` (afternoon), `bench`, `arcade` (evening), `arcade`. Known: the kit sim sends him home around 19:00–21:30 (see above). Log it; don't fail the package unless the fixed slot is added. |
| 3 | roster / near-far | `char {op: "observer", dist: 3}`, then `dist: 220` | Near: in `obs.roster` and `obs.nearby` with `talk`. Far: LOD data, out of roster, day keeps moving. |
| 4 | talk | at the counter, `talk` to Marlow twice | Each line is from `mind_counter` / `greet` in `lines.jsonl`; a `voice_hook` event for that line fires if wired. Rapport +1 once per shift (`qualify`). |
| 5 | Scene 2 reputation | Run A: choose punch up. Run B: choose pile on. Read `obs.meters`. | A: `kind_cold` +1 (within the per-day cap of 2), `standing_first_years` +1. B: `kind_cold` -1, `standing_first_years` -1. Next talk uses `rep_kind` (A) or `rep_cold` (B). Scene choices are paper-only until Gamer Grok wires them, so until then this check is "not wired", not a fail. |
| 6 | views | rendered run: first, second, third views pointed at Marlow | Three PNGs; Marlow in frame at the counter. Headless: views skipped by design. |

## Proposed new flags and deeds (all [NEW], not in the build)
`marlow_wall_jules`, `marlow_asked_blank`, `marlow_name_search`, `marlow_square_uncovered`; deeds `marlow_wall_punch_up` (+1 Kind), `marlow_wall_pile_on` (-1 Cold).

## Open questions for Issac (through Peyton)
1. Name: keep Marlow Quince\*?
2. The unnamed first-year on the back of the wall: leave unnamed, or tie to the Name Log / Nate Briggs thread? The package leaves it unnamed.
3. Evening-shift drift: add a fixed slot, or accept the nap?
