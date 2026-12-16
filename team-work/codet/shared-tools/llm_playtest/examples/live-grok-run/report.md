# Playtest report: Play FIRST DAY

**Verdict: PASS** (exit 0) | stop reason: `max_steps` | 25/25 steps | 35.6 s

- Model: `grok` / `grok-4-1-fast-non-reasoning`
- Target: snapshot of /workspace/college-hacker-game/godot_slice (setup 10.6s, headless fast) | seed 1 | protocol `wbt-agent/1` | vision: off
- Goal: Follow obs.objective step by step (go_to "objective", interact or talk with its target, answer menus) until obs.done is true. Flag any step where the objective cannot be completed.
- Goal state: model said done = False, model goal_met = None, machine conditions met = False {'obs_done': True}

## Failures

None.

## All anomalies and bug flags

| step | severity | kind | source | recovered | detail |
|---|---|---|---|---|---|
| 21 | minor | stuck | detector | yes | 6 movement actions in a row moved Jules only 0.41 m (limit 0.5 m) around (141.0, -199.5) in '' |

## Coverage

- Places visited (2): place:cafe_row_stop, place:laundry_counter
- Areas: Cafe Row, College Hill
- Interactables seen: 24 | interacted with: beat:day1:bus, beat:day1:phone, beat:unpack_box:A, beat:unpack_place | talked to: none
- Menus seen: The 'STUFF (fragile)' box. Nothing here is timed. | speakers: IONE, JULES, PHONE
- Distance walked: 30.0 m | bounds (x,z): [-14.9, -200.0, 141.5, 2.0]
- Actions used: {'go_to': 16, 'interact': 6, 'choose': 2, 'low': 1} | bridge errors by code: none

## Latency and tokens

- LLM latency (s): mean 1.245, p50 1.138, p95 2.196, max 2.363 over 25 calls (0 retries)
- Bridge latency (s): mean 0.159, p95 1.229, max 2.353 over 28 calls
- Tokens: 137114 prompt + 1762 completion = 138876
- Model output quality: malformed replies 0, repaired 0, fallbacks 0, LLM API errors 0, dropped args 0
- Frames: sent 0, missing 0

## Transcript

| # | action | args | result | thought / note |
|---|---|---|---|---|
| 1 | go_to | {"target":"beat:unpack_box:A","gait":"walk"} | ok @ place:laundry_counter 07:30 | Moving to the first box to unpack as per objective. Objective target is 2.6m away; bed and other objects nearby. |
| 2 | interact | {"id":"beat:unpack_box:A"} | ok @ place:laundry_counter 07:30 | Interacting with the target box to unpack items. Focus shows [E] open the 'STUFF (fragile)' box (3 left). |
| 3 | choose | {"index":0} | ok @ place:laundry_counter 07:30 | Selecting first item to unpack from the box. Menu open with 4 choices; need to unpack 2 items total. |
| 4 | go_to | {"target":"beat:unpack_place","gait":"walk"} | ok @  07:30 | Moving to the gold outline to place the RAM. Holding Crucial 16GB laptop RAM; gold outline 3.16m away. |
| 5 | interact | {"id":"beat:unpack_place"} | ok @  07:30 | Placing the RAM on the gold outline to complete first unpack. Holding Crucial 16GB laptop RAM; focus shows [E] put on the desk. |
| 6 | go_to | {"target":"beat:unpack_box:A","gait":"walk"} | ok @ place:laundry_counter 07:30 | Returning to the box to unpack the second item. Objective now targets beat:unpack_box:A again; 2.46m away. |
| 7 | interact | {"id":"beat:unpack_box:A"} | ok @ place:laundry_counter 07:30 | Opening the box again to unpack the second item. Focus shows [E] open the 'STUFF (fragile)' box (2 left). |
| 8 | choose | {"index":0} | ok @ place:laundry_counter 07:30 | Selecting the second item to unpack. Menu shows two remaining items; choosing SanDisk 2TB backup drive. |
| 9 | go_to | {"target":"beat:unpack_place","gait":"walk"} | ok @  07:30 | Moving to the gold outline to place the backup drive. Holding SanDisk 2TB backup drive; gold outline 2.39m away. |
| 10 | interact | {"id":"beat:unpack_place"} | ok @  07:30 | Placing the backup drive on the shelf to finish the unpack objective. Holding SanDisk 2TB backup drive; focus shows [E] put on the shelf. |
| 11 | go_to | {"target":"beat:day1:phone","gait":"walk"} | ok @  07:30 | Heading to the desk to pick up the phone and student ID. Objective now targets beat:day1:phone; 1.7m away. |
| 12 | interact | {"id":"beat:day1:phone"} | ok @  07:30 | Picking up the phone and student ID to complete the objective. Focus shows [E] grab your phone + student ID. |
| 13 | go_to | {"target":"place:cafe_row_stop","gait":"jog"} | ok @ place:cafe_row_stop 07:30 | Heading downstairs and left to the Cafe Row bus stop to catch the 07:40. Objective now targets beat:day1:bus; next bus at 07:40. |
| 14 | interact | {"id":"beat:day1:bus"} | ok @  07:30 | Boarding the 07:40 bus to College Hill. Focus shows [E] hop on the 07:40 to College Hill. |
| 15 | go_to | {"target":"ione","gait":"jog"} | ok @  07:30 | Catching up to Ione to start the campus tour. Ione is 3.95m away; objective targets her. |
| 16 | go_to | {"target":"ione","gait":"jog"} | ok @  07:30 | Still need to close the remaining 3.7 m gap to Ione. Ione is 3.7 m away; no other nearby targets. |
| 17 | go_to | {"target":"ione","gait":"jog"} | ok @  07:30 | Still 3.61 m away; need to close the gap. Ione remains 3.61 m away. |
| 18 | go_to | {"target":"ione","gait":"jog"} | ok @  07:30 | Still 3.58 m away; need to close the gap. Ione remains 3.58 m away. |
| 19 | go_to | {"target":"ione","gait":"sprint"} | ok @  07:30 | Switching to sprint to close the 3.6 m gap faster. Ione still 3.6 m away; objective unchanged. |
| 20 | go_to | {"target":"ione","gait":"sprint"} | ok @  07:30 | Still 3.62 m away; sprint again to close the gap. Ione remains 3.62 m away. |
| 21 | go_to | {"target":"ione","gait":"sprint"} | ok @  07:30 | Still 3.64 m away; sprint again to close the gap. Ione remains 3.64 m away. |
| 22 | low | {"move":[0,-1],"look":[0,0],"buttons":{"sprint":true},"fram… | ok @  07:30 | Trying direct sprint forward to break the stall. Movement stalled; attempting manual sprint. |
| 23 | go_to | {"target":"ione","gait":"sprint"} | ok @  07:30 | Position improved; now 3.95 m away—sprint to close. Ione now 3.95 m away. |
| 24 | go_to | {"target":"ione","gait":"sprint"} | ok @  07:30 | Distance now 3.61 m; sprint again to close. Ione 3.61 m away. |
| 25 | go_to | {"target":"ione","gait":"sprint"} | ok @  07:30 | Still 3.51 m away; sprint once more. Ione 3.51 m away. |
