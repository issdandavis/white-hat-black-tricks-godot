# Test plan: Odessa Vane* (AgentBridge)

For Gamer Grok's `tools/agent_client/test_character.py odessa_vane` (brief `godot_slice/docs/briefs/2026-12-09_characters_day2_controls.md`, Part 1b). Peyton didn't run Godot. These are the checks and what should be seen.

Setup: import `character.json` (plus `world_overlay.json` places) into the NPC kit path, opt-in with `-- --agentic-npcs`. Bridge on with `-- --agent-bridge --agent-seed 1`. Start from `reset`. Write `logs/agent_runs/char_odessa_vane.jsonl` and a `.md` summary.

| # | Check | Bridge steps | Expected observation |
|---|---|---|---|
| 1 | **Spawn / locate** | `reset {seed: 1}`, then `places`, then `go_to {target: "place:rec_center"}` at about 10:00 | `place:rec_center` is in `places`. Odessa appears in `obs.nearby` as a person named `Odessa Vane* (equipment desk)` (or her engine name) within 15 m, with `talk` in `verbs`. No errors. |
| 2 | **Routine step** | From 07:00, `wait` forward in steps: 07:45, 10:00, 12:30, 15:00, 17:45, 19:00, 20:30, 23:30. `go_to` the spot each time. | She is at `quad_bench` at 07:45, `rec_center` at 10:00, `commons_steps` at 12:30, `rec_center` at 15:00 and 17:45, `bakery_counter` at 19:00, `library_desk` at 20:30, and hidden at `home_b` at 23:30. Known kit-sim drift: on some seeds she leaves the afternoon desk early (see `character.md`). Log it; don't fail the package for it unless the authored plan is used. |
| 3 | **Roster visibility** | `observe` with Jules at `rec_center` (near). Then `go_to` a far place (for example `place:cedar_ridge` or Cafe Row) and `observe` again. | Near: she's listed in `obs.nearby` (and in the observer roster once Phase B lands). Far: she isn't in `nearby`, but her timetable still advances as data (Phase B "data-simulated when far"). Until Phase B exists, only the near half can pass. Note that. |
| 4 | **Talk** | At the desk, `talk {id: "town:Odessa Vane* (equipment desk)"}` | `obs.dialogue.speaker` is Odessa and `line` is one of her `greet` / `run_equipment_desk` lines from `lines.jsonl`. A voice-hook event `voice:odessa_vane:*` shows in `obs.events` if the stub is wired. Jules's `rel` for her gets one qualifying visit for the shift. |
| 5 | **Reaction to a choice** | Run the Day 2 ID beat twice from the same seed. Run A: `choose` return, then give the ID back. Run B: `choose` sell. Go to `rec_center` after 13:15 and `talk` to Odessa. | Run A: her line is from `rep_kind` ("...Returned with honor. That's going in the good column."). Run B: her line is from `rep_cold` ("The desk has heard things..."), even if meters later move toward Kind. `obs.meters` and `id_choice` in the log confirm which run is which. |
| 6 | **Third-person view** | At the desk, next to her, send `observe` with `"views": ["third"]` (rendered run, not `--agent-fast`). Also ask for `"first"` and `"second"` if cheap. | `obs.views.third` is a PNG path. Jules is seen from behind on the chase cam, with Odessa in frame or nearby. No wall clipping. In `--agent-fast` the view is `null` with `_unavailable`, which is expected. |

Pass rule: checks 1, 4, 5 and 6 pass, and check 2 passes for the morning desk and evening spots. Check 3 passes on the near half now.
