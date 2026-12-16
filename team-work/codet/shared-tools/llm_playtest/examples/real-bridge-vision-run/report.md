# Playtest report: Explore the starting area

**Verdict: PASS** (exit 0) | stop reason: `max_steps` | 4/4 steps | 185.96 s

- Model: `mock` / `mock-playtester` (explore)
- Target: snapshot of /workspace/college-hacker-game/godot_slice (setup 5.1s, rendered under xvfb) | seed 1 | protocol `wbt-agent/1` | vision: on
- Goal: Look around the starting area: walk to at least three different named places or objects, check what is nearby at each, and note anything that looks wrong.
- Goal state: model said done = False, model goal_met = None, machine conditions met = False {'min_places': 3}

## Failures

None.

## All anomalies and bug flags

None.

## Coverage

- Places visited (1): place:laundry_counter
- Areas: Cafe Row
- Interactables seen: 15 | interacted with: none | talked to: npc:Dot*
- Menus seen: none | speakers: Dot*
- Distance walked: 4.6 m | bounds (x,z): [-3.5, -10.3, -2.1, -8.3]
- Actions used: {'go_to': 2, 'talk': 1, 'interact': 1} | bridge errors by code: {'not_in_focus': 1}

## Latency and tokens

- LLM latency (s): mean 0.0, p50 0.0, p95 0.0, max 0.0 over 4 calls (0 retries)
- Bridge latency (s): mean 23.243, p95 111.662, max 111.662 over 8 calls
- Tokens: 9719 prompt + 150 completion = 9869
- Model output quality: malformed replies 0, repaired 0, fallbacks 0, LLM API errors 0, dropped args 0
- Frames: sent 10, missing 0

## Transcript

| # | action | args | result | thought / note |
|---|---|---|---|---|
| 1 | go_to | {"target":"npc:Dot*","gait":"walk"} | ok @ place:laundry_counter 07:30 | walk up to Dot*  |
| 2 | talk | {"id":"npc:Dot*"} | ok @ place:laundry_counter 07:30 | say hi  |
| 3 | interact | {"id":"place:laundry_counter"} | ERR not_in_focus | use laundry counter  |
| 4 | go_to | {"target":"beat:unpack_box:C","gait":"jog"} | ok @ place:laundry_counter 07:30 | approach the 'SOMEDAY' box  |
