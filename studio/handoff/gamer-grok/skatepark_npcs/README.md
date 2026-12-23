# skatepark_npcs — Skatepark NPC Reactions & Day-Cycle Hangout Engine

Deterministic, dependency-free Python engine for the "A Day at the Skatepark" demo:
lively local NPCs rotate hangouts from morning to dusk and react to the player's
skate events (landed tricks, combo milestones, bails, carve lines, near misses).

Every run is reproducible from (seed, time_of_day, skate_events). Randomness only
comes from XorShift32.for_stream(seed, event_index, npc_id, purpose), which is
byte-identical to agentic_npc.rng.

## Use

    from skatepark_npcs import SkateparkNPCEngine
    e = SkateparkNPCEngine(seed=7, time_of_day="morning")
    rec = e.handle_event({"type": "trick_landed", "t": 5, "trick": "kickflip",
                          "zone": "bowl_lip", "air_height": 0.6, "cleanliness": 0.9})
    rec["reactions"]   # list of Godot-ready payloads
    e.set_time_of_day("golden_hour", 60)
    save = e.to_json(); e2 = SkateparkNPCEngine.from_json(save)

CLI demo (morning to dusk, sample tricks/combos/bails):

    python simulate_day.py --seed 7 --out timeline.json
    python simulate_day.py --export-config        # writes data/skatepark_roster_and_reactions.json

## Events
| type | fields |
|---|---|
| trick_landed | trick, optional combo (else auto combo within 4 s window), air_height (m), cleanliness 0-1, zone, t |
| trick_combo_milestone | combo (3, 5+), zone, t |
| bail | severity minor/hard, board_flew bool, zone, t |
| carve_line, near_miss | zone, t |

## Reaction payload (Godot-ready)
npc_id, target_zone, facing_target, reaction_type, intensity, bark_text, animation_clip_id, emotion_tag, duration_s, audio_cue
(+ extras such as sees_from_zone, combo, moves_to_zone, park_wide, idle_clip_id).

## Layout
- skatepark_npcs/roster.py — zones, phases, 8-NPC cast + schedules, clip/bark/audio tables, tuning
- skatepark_npcs/engine.py — state machine
- skatepark_npcs/rng.py — deterministic RNG
- skatepark_npcs/simulate.py, simulate_day.py — demo session + CLI
- data/ — exported config + seed-7 demo timeline
- tests/ — pytest tests

Godot adapter + handoff: college-hacker-game/studio/handoff/gamer-grok/skatepark_npcs/.
