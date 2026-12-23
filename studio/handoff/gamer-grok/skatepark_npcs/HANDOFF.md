# Handoff: Skatepark NPC Reactions & Day-Cycle Hangout Engine

For: Gamer Grok (skatepark demo scene). From: Codet. Status: Python engine tested; GDScript adapter written but NOT run in Godot (Codet is barred from running Godot this pass), so please do a first parse/run check.

## Files in this folder
- skatepark_npc_director.gd — zero-dependency Godot 4 adapter (class_name SkateparkNpcDirector). Ports the Python state machine and the deterministic RNG.
- skatepark_roster_and_reactions.json — zones, adjacency (line of sight), 4 day phases, 8-NPC cast with traits + schedules, clip slots, barks, audio cues, tuning. The adapter reads this; edit data here, not code.
- demo_day_timeline_seed7.json — reference output of the Python engine for seed 7 (use it to check the GDScript gives the same reactions).
- README.md — Python package overview.

Python source: /workspace/shared-tools/skatepark_npcs/ (CLI: python simulate_day.py --seed 7).

## Drop-in steps
1. Copy skatepark_npc_director.gd and skatepark_roster_and_reactions.json into the demo project (same folder, e.g. res://skatepark_npcs/). If the JSON lives elsewhere, pass its path as the 3rd arg of setup().
2. Add the director to the scene:
       var director := SkateparkNpcDirector.new()
       add_child(director)
       director.setup(7, "morning")
3. Connect signals:
       director.npc_reaction.connect(_on_npc_reaction)          # one Dictionary per NPC reaction
       director.time_of_day_changed.connect(_on_tod)            # phase + rotation record
       director.crowd_changed.connect(_on_crowd)                # density/energy/by_zone
4. Place NPC nodes using director.hangout_table() (zone, activity, idle_clip_id per NPC) and move them on rotation records.
5. Call the skate hooks from the player/skate controller.

## Signal / call API
| Call | Meaning |
|---|---|
| setup(seed, start_phase, config_path="") | load config and place NPCs by schedule |
| set_time_of_day("morning"/"midday"/"golden_hour"/"dusk", t=-1) | rotate hangouts; emits time_of_day_changed |
| on_trick_landed(trick, combo, air_height, cleanliness, zone, t=-1, player_id="player") | combo <= 0 means auto-combo (continues if last land within 4 s) |
| on_combo_milestone(combo, zone, trick="combo", t=-1) | 3x / 5x+ park-wide callout + gather |
| on_bail(severity "minor"/"hard", board_flew, zone, t=-1, player_id="player") | wince, check-in, board retrieve, encouragement |
| on_carve_line(zone, t=-1) / on_near_miss(zone, t=-1) | nods / head turns / sidesteps |
| handle_event(dict) | same event dicts as the JSON timeline |
| advance_to(t) | move the engine clock (clears busy helpers, decays hype, resets combo) |
| crowd(), hangout_table(), present_npcs(), to_save_dict() | queries |
| last_error | text of the last rejected call |

t is optional seconds on the engine clock; pass it (or call advance_to) so cooldowns and combo windows work. Passing a t earlier than the current clock is rejected.

Each npc_reaction Dictionary has:
npc_id, target_zone, facing_target, reaction_type, intensity (0-1), bark_text, animation_clip_id, emotion_tag, duration_s, audio_cue.
Extras: sees_from_zone, combo, park_wide, moves_to_zone (helper/retriever walks there), idle_clip_id + activity (rotation payloads).
facing_target is "player" (or the player_id), "board", a zone id, or "exit".

reaction_type values: cheer, board_tap, clap, nod, film_clip, park_callout, gather, wince, check_in, kneel_check_in, retrieve_board, encourage, sidestep, head_turn, impressed_nod, arrive_park, rotate_hangout, leave_park.

## Behaviour summary
- Zones: flatground_warmup, bowl_lip, rail_bench_overlook, boombox_curb, ramp_deck, snack_shade. Line of sight = same or adjacent zone.
- Cast (8): Marisol Vega (bowl, hype .90), Theo Kang (rails .60), Priya Raman (filmer .95), Gus Okafor (boombox DJ .80), June Park (hype friend .95), Dev Osei (mentor, empathy .95), Lena Fischer (beginner .60), Nico Alvarez (ramp .75).
- Crowd by phase: morning 4 present / energy .35; midday 8 / .65; golden hour 7 / .85 (Priya filming the bowl); dusk 6 / .45 (crew drifts to boombox curb and ledges).
- Combos raise reaction intensity and crowd energy; milestone 5x+ gets dance celebrations.
- Bail: visible NPCs wince (minor = Hit_Chest, hard = Hit_Knockback); most empathetic visible NPC goes to check in (hard = kneel); if board_flew the nearest other NPC retrieves the board; another NPC barks encouragement. Helpers return to their hangout after 4 s (minor) / 8 s (hard) plus the reaction duration.
- Anti-spam: per-NPC cooldowns per channel: trick 1.5 s, milestone 4 s, bail 3 s, pass 1 s. Throttled NPC ids are listed in record.throttled.

## Clip ID mapping (all verified present in the live 9-pack / 146-clip motion_packs bank)
| slot | clip id | pack | source description |
|---|---|---|---|
| hype_big | UAL2_Yes | universal_game_anims | Yes |
| hype_call | UAL2_Idle_Rail_Call | universal_game_anims | Idle Rail Call |
| hype_dance | UAL1_Dance_Loop | universal_game_anims | Dance Loop |
| clap | UAL1_Interact | universal_game_anims | Interact (stand-in: no clap clip in bank) |
| board_tap | UAL1_PickUp_Table | universal_game_anims | PickUp Table (stand-in: bend down) |
| film | UAL2_Idle_TalkingPhone_Loop | universal_game_anims | Idle TalkingPhone Loop (phone held up) |
| wince_minor | UAL1_Hit_Chest | universal_game_anims | Hit Chest |
| wince_hard | UAL2_Hit_Knockback | universal_game_anims | Hit Knockback |
| check_in | 18_08 | campus_social | conversation - explain with hand gestures |
| kneel_check | UAL1_Fixing_Kneeling | universal_game_anims | Fixing Kneeling |
| retrieve_board | 02_06 | vr_interact | bend over, scoop up, rise |
| carry_board | UAL2_Walk_Carry_Loop | universal_game_anims | Walk Carry Loop (optional carry-back) |
| encourage | 141_16 | campus_social | Wave Hello |
| nod | UAL2_Yes | universal_game_anims | Yes |
| impressed | UAL2_Idle_FoldArms_Loop | universal_game_anims | Idle FoldArms Loop |
| head_turn | UAL1_Idle_Loop | universal_game_anims | Idle Loop (turn head procedurally) |
| sidestep | 127_13 | tactical_fps | Run Side Step Left |
| jog | UAL1_Jog_Fwd_Loop | universal_game_anims | Jog Fwd Loop |
| walk | UAL1_Walk_Loop | universal_game_anims | Walk Loop |
| idle_skating | 134_06 | parkour_agility | Skateboard Push Turn Left |
| idle_warming_up | 111_32 | campus_social | Stretch and yawn |
| idle_sitting_ledge | UAL2_Idle_Rail_Loop | universal_game_anims | Idle Rail Loop |
| idle_filming | UAL2_Idle_TalkingPhone_Loop | universal_game_anims | Idle TalkingPhone Loop |
| idle_resting_boombox | 82_05 | campus_social | sitting on ground relaxing |
| idle_watching_bowl | UAL2_Idle_FoldArms_Loop | universal_game_anims | Idle FoldArms Loop |
| idle_snacking | UAL2_Consume | universal_game_anims | Consume |
| idle_chatting | UAL1_Sitting_Talking_Loop | universal_game_anims | Sitting Talking Loop |

24 distinct clip ids. audio_cue strings (sfx_crowd_cheer_small, sfx_board_tap, sfx_phone_shutter, sfx_crowd_ooh_loud, ...) are suggestions; no audio assets are shipped.

## Example output (seed 7, golden hour)
    [02:10.0] golden_hour trick_landed frontside air combo=1 @ bowl_lip
          marisol  cheer      i=0.89 UAL2_Idle_Rail_Call         stoked "That's the one!"
          priya    film_clip  i=0.80 UAL2_Idle_TalkingPhone_Loop focused "Got it on film!"
          nico     cheer      i=0.82 UAL2_Idle_Rail_Call         stoked "That's the one!"
    [01:40.0] midday bail severity=hard board_flew=True @ bowl_lip helper=june retriever=marisol
          june     kneel_check_in i=0.85 UAL1_Fixing_Kneeling  caring "Anything hurt?"
          marisol  retrieve_board i=0.60 02_06                 helpful "Here's your board, champ."
          priya    encourage      i=0.55 141_16                supportive "Run it back!"

## Known caveats
- GDScript not executed yet; parity check: replay demo_day_timeline_seed7.json events through the adapter and compare reactions.
- Float formatting: Python rounds halves to even, Godot snappedf rounds halves away from zero, so an intensity landing exactly on x.xxx5 could differ by 0.001 in display only.
- clap / board_tap use stand-in clips (noted above) until dedicated clips exist.
