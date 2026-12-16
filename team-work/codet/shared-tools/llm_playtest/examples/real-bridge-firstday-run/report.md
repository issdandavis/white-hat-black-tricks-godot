# Playtest report: Play FIRST DAY

**Verdict: PASS** (exit 0) | stop reason: `error_streak` | 40/40 steps | 19.43 s

- Model: `mock` / `mock-playtester` (explore)
- Target: snapshot of /workspace/college-hacker-game/godot_slice (setup 5.0s, headless fast) | seed 1 | protocol `wbt-agent/1` | vision: off
- Goal: Follow obs.objective step by step (go_to "objective", interact or talk with its target, answer menus) until obs.done is true. Flag any step where the objective cannot be completed.
- Goal state: model said done = False, model goal_met = None, machine conditions met = False {'obs_done': True}

## Failures

None.

## All anomalies and bug flags

| step | severity | kind | source | recovered | detail |
|---|---|---|---|---|---|
| 37 | minor | error_streak | detector |  | the last 5 bridge calls all failed ({'busy': 5}) (persisted 3 more steps) |

## Coverage

- Places visited (5): place:cafe_counter, place:cafe_row_stop, place:hill_stop, place:landing, place:laundry_counter
- Areas: Cafe Row, College Hill
- Interactables seen: 28 | interacted with: beat:day1:bus, beat:day1:phone, beat:landing_sit, beat:unpack_box:A, beat:unpack_box:C, beat:unpack_place | talked to: npc:Dot*
- Menus seen: The 'SOMEDAY' box. Nothing here is timed., The 'STUFF (fragile)' box. Nothing here is timed. | speakers: Dot*, IONE, JULES, PHONE
- Distance walked: 49.4 m | bounds (x,z): [-15.3, -200.0, 141.5, 1.8]
- Actions used: {'go_to': 17, 'interact': 17, 'choose': 3, 'talk': 3} | bridge errors by code: {'not_in_focus': 6, 'too_far': 1, 'busy': 8}

## Latency and tokens

- LLM latency (s): mean 0.0, p50 0.0, p95 0.0, max 0.0 over 40 calls (0 retries)
- Bridge latency (s): mean 0.451, p95 2.255, max 7.08 over 43 calls
- Tokens: 179021 prompt + 1462 completion = 180483
- Model output quality: malformed replies 0, repaired 0, fallbacks 0, LLM API errors 0, dropped args 0
- Frames: sent 0, missing 0

## Transcript

| # | action | args | result | thought / note |
|---|---|---|---|---|
| 1 | go_to | {"target":"objective"} | ok @ place:laundry_counter 07:30 | follow the objective  |
| 2 | interact | {"id":"beat:unpack_box:A"} | ok @ place:laundry_counter 07:30 | do the objective  |
| 3 | choose | {"index":0} | ok @ place:laundry_counter 07:30 | answer the menu  |
| 4 | go_to | {"target":"objective"} | ok @  07:30 | follow the objective  |
| 5 | interact | {"id":"beat:unpack_place"} | ok @  07:30 | do the objective  |
| 6 | interact | {"id":"beat:unpack_box:A"} | ok @ place:laundry_counter 07:30 | do the objective  |
| 7 | choose | {"index":0} | ok @ place:laundry_counter 07:30 | answer the menu  |
| 8 | go_to | {"target":"objective"} | ok @  07:30 | follow the objective  |
| 9 | go_to | {"target":"npc:Dot*","gait":"walk"} | ok @ place:laundry_counter 07:30 | walk up to Dot*  |
| 10 | talk | {"id":"npc:Dot*"} | ok @ place:laundry_counter 07:30 | say hi  |
| 11 | interact | {"id":"place:laundry_counter"} | ERR not_in_focus | use laundry counter  |
| 12 | go_to | {"target":"beat:unpack_box:C","gait":"jog"} | ok @ place:laundry_counter 07:30 | approach the 'SOMEDAY' box  |
| 13 | interact | {"id":"beat:unpack_box:C"} | ok @ place:laundry_counter 07:30 | use the 'SOMEDAY' box  |
| 14 | choose | {"index":0} | ok @ place:laundry_counter 07:30 | answer the menu  |
| 15 | interact | {"id":"beat:bed"} | ERR not_in_focus | use your bed  |
| 16 | interact | {"id":"beat:unpack_box:A"} | ERR not_in_focus | use the 'STUFF (fragile)' box  |
| 17 | interact | {"id":"beat:unpack_place"} | ok @ place:laundry_counter 07:30 | use the gold outline for what you're holding  |
| 18 | go_to | {"target":"objective"} | ok @ place:laundry_counter 07:30 | follow the objective  |
| 19 | interact | {"id":"beat:day1:phone"} | ok @ place:laundry_counter 07:30 | do the objective  |
| 20 | go_to | {"target":"objective"} | ok @ place:cafe_row_stop 07:30 | follow the objective  |
| 21 | interact | {"id":"beat:day1:bus"} | ok @  07:30 | do the objective  |
| 22 | go_to | {"target":"objective"} | ok @  07:30 | follow the objective  |
| 23 | go_to | {"target":"objective"} | ok @  07:30 | follow the objective  |
| 24 | go_to | {"target":"objective"} | ok @  07:30 | follow the objective  |
| 25 | go_to | {"target":"place:hill_stop","gait":"jog"} | ok @ place:hill_stop 07:30 | approach College Hill bus stop  |
| 26 | interact | {"id":"place:hill_stop"} | ERR too_far | use College Hill bus stop  |
| 27 | go_to | {"target":"place:cafe_counter"} | ok @ place:cafe_counter 07:30 | visit cafe counter  |
| 28 | talk | {"id":"npc:Mara"} | ERR not_in_focus | say hi  |
| 29 | go_to | {"target":"npc:Theo* (3A)","gait":"walk"} | ok @ place:landing 07:30 | walk up to Theo* (3A)  |
| 30 | talk | {"id":"npc:Theo* (3A)"} | ERR not_in_focus | say hi  |
| 31 | interact | {"id":"place:landing"} | ERR not_in_focus | use landing  |
| 32 | interact | {"id":"beat:landing_sit"} | ok @ place:landing 07:30 | use the landing couch  |
| 33 | go_to | {"target":"place:washers","gait":"jog"} | ERR busy | approach washers  |
| 34 | interact | {"id":"place:washers"} | ERR busy | use washers  |
| 35 | go_to | {"target":"place:cafe_counter","gait":"jog"} | ERR busy | approach cafe counter  |
| 36 | interact | {"id":"place:cafe_counter"} | ERR busy | use cafe counter  |
| 37 | go_to | {"target":"beat:radio","gait":"jog"} | ERR busy | approach the radio  |
| 38 | interact | {"id":"beat:radio"} | ERR busy | use the radio  |
| 39 | go_to | {"target":"beat:counter","gait":"jog"} | ERR busy | approach Mara's counter  |
| 40 | interact | {"id":"beat:counter"} | ERR busy | use Mara's counter  |
