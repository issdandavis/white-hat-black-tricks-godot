# Playtest report: Explore the starting area

**Verdict: FAIL** (exit 1) | stop reason: `error_streak` | 18/40 steps | 4.35 s

- Model: `mock` / `mock-playtester` (explore)
- Target: snapshot of /workspace/college-hacker-game/godot_slice (setup 5.5s, headless fast) | seed 1 | protocol `wbt-agent/1` | vision: off
- Goal: Look around the starting area: walk to at least three different named places or objects, check what is nearby at each, and note anything that looks wrong.
- Goal state: model said done = False, model goal_met = None, machine conditions met = False {'min_places': 3}

## Failures

| step | severity | kind | count | detail |
|---|---|---|---|---|
| 15 | major | error_streak | 1 | the last 5 bridge calls all failed ({'busy': 5}) (persisted 3 more steps) |

## All anomalies and bug flags

| step | severity | kind | source | recovered | detail |
|---|---|---|---|---|---|
| 15 | major | error_streak | detector |  | the last 5 bridge calls all failed ({'busy': 5}) (persisted 3 more steps) |

## Coverage

- Places visited (1): place:laundry_counter
- Areas: Cafe Row
- Interactables seen: 16 | interacted with: beat:unpack_box:C, beat:unpack_place, pc | talked to: npc:Dot*
- Menus seen: The 'SOMEDAY' box. Nothing here is timed. | speakers: Dot*
- Distance walked: 8.2 m | bounds (x,z): [-4.6, -11.7, -2.1, -8.3]
- Actions used: {'go_to': 8, 'talk': 1, 'interact': 8, 'choose': 1} | bridge errors by code: {'not_in_focus': 3, 'busy': 8}

## Latency and tokens

- LLM latency (s): mean 0.0, p50 0.0, p95 0.0, max 0.0 over 18 calls (0 retries)
- Bridge latency (s): mean 0.207, p95 1.214, max 2.218 over 21 calls
- Tokens: 75993 prompt + 662 completion = 76655
- Model output quality: malformed replies 0, repaired 0, fallbacks 0, LLM API errors 0, dropped args 0
- Frames: sent 0, missing 0

## Transcript

| # | action | args | result | thought / note |
|---|---|---|---|---|
| 1 | go_to | {"target":"npc:Dot*","gait":"walk"} | ok @ place:laundry_counter 07:30 | walk up to Dot*  |
| 2 | talk | {"id":"npc:Dot*"} | ok @ place:laundry_counter 07:30 | say hi  |
| 3 | interact | {"id":"place:laundry_counter"} | ERR not_in_focus | use laundry counter  |
| 4 | go_to | {"target":"beat:unpack_box:C","gait":"jog"} | ok @ place:laundry_counter 07:30 | approach the 'SOMEDAY' box  |
| 5 | interact | {"id":"beat:unpack_box:C"} | ok @ place:laundry_counter 07:30 | use the 'SOMEDAY' box  |
| 6 | choose | {"index":0} | ok @ place:laundry_counter 07:30 | answer the menu  |
| 7 | interact | {"id":"beat:bed"} | ERR not_in_focus | use your bed  |
| 8 | interact | {"id":"beat:unpack_box:A"} | ERR not_in_focus | use the 'STUFF (fragile)' box  |
| 9 | interact | {"id":"beat:unpack_place"} | ok @ place:laundry_counter 07:30 | use the gold outline for what you're holding  |
| 10 | interact | {"id":"pc"} | ok @ place:laundry_counter 07:30 | use your PC (CampusOS)  |
| 11 | interact | {"id":"beat:day1:phone"} | ERR busy | use phone + student ID  |
| 12 | go_to | {"target":"beat:radio","gait":"jog"} | ERR busy | approach the radio  |
| 13 | interact | {"id":"beat:radio"} | ERR busy | use the radio  |
| 14 | go_to | {"target":"place:cafe_counter"} | ERR busy | visit cafe counter  |
| 15 | go_to | {"target":"place:bench"} | ERR busy | visit bench  |
| 16 | go_to | {"target":"place:cafe_counter"} | ERR busy | visit cafe counter  |
| 17 | go_to | {"target":"place:cafe_counter"} | ERR busy | visit cafe counter  |
| 18 | go_to | {"target":"place:cafe_counter"} | ERR busy | visit cafe counter  |
