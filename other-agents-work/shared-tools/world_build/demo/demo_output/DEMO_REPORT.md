# world_build demo: 3 agents build Harbor Mini in parallel

Result: **PASS** in 3.7 s. 101 ops in the logs (planned 101), 9 seam conflicts resolved by back-off, validation: 0 errors, 0 warnings.

## Checks

- PASS all_agents_finished
- PASS hash_chains_verify
- PASS no_duplicate_ops
- PASS no_lost_ops
- PASS ops_attributed_to_right_agent
- PASS every_planned_op_landed
- PASS intruder_refused
- PASS dead_lease_taken_over
- PASS seam_contention_happened_and_resolved
- PASS crash_retry_not_duplicated
- PASS world_validates_with_0_errors
- PASS diff_sees_oops
- PASS rollback_restores_state

## Timeline

- + 0.00s `director` ghost_builder holds r2_1 for 1.5 s and then dies (no heartbeat)
- + 0.01s `cafe_builder` claimed r0_0
- + 0.01s `campus_builder` probe: r2_1 refused (region r2_1 is held by ghost_builder for another 1s)
- + 0.02s `campus_builder` claimed r2_0
- + 0.03s `campus_builder` r2_0 zones: 5 ops -> seq 5 (seams r1_0|r2_0, r1_1|r2_0, r2_0|r2_1)
- + 0.03s `campus_builder` r2_0 halls: 2 ops -> seq 7
- + 0.03s `campus_builder` r2_0 quad: 9 ops -> seq 16
- + 0.04s `cafe_builder` r0_0 zones: 4 ops -> seq 4 (seams r0_0|r0_1, r0_0|r1_0, r0_0|r1_1)
- + 0.04s `cafe_builder` r0_0 shops: 3 ops -> seq 7
- + 0.04s `plaza_builder` claimed r1_0
- + 0.05s `plaza_builder` r1_0 zones: 5 ops -> seq 5 (seams r0_0|r1_0, r0_1|r1_0, r1_0|r1_1, r1_0|r2_0, r1_0|r2_1)
- + 0.05s `plaza_builder` r1_0 civic: 1 ops -> seq 6
- + 0.05s `plaza_builder` r1_0 skate_plaza: 9 ops -> seq 15
- + 0.05s `plaza_builder` r1_0 busker: 4 ops -> seq 19
- + 0.06s `campus_builder` r2_0 front_st_east: 1 ops -> seq 17 (seams r1_0|r2_0, r1_1|r2_0, r2_0|r2_1)
- + 0.06s `campus_builder` r2_1 busy (region r2_1 is held by ghost_builder for another 1s); waiting
- + 0.06s `cafe_builder` r0_0 cafe_terrace: 9 ops -> seq 16
- + 0.07s `plaza_builder` r1_0 front_st_mid: 2 ops -> seq 21 (seams r0_0|r1_0, r0_1|r1_0, r1_0|r1_1, r1_0|r2_0, r1_0|r2_1)
- + 0.07s `plaza_builder` waiting at barrier 'bus_stop' to race the neighbour
- + 0.07s `intruder` claim r1_0 refused: region r1_0 is held by plaza_builder for another 300s
- + 0.07s `intruder` write to r1_0 refused: intruder does not hold region r1_0 (held by plaza_builder); run `wb claim r1_0` first
- + 0.07s `cafe_builder` r0_0 street_kit: 7 ops -> seq 23
- + 0.08s `cafe_builder` r0_0 npcs: 3 ops -> seq 26
- + 0.08s `cafe_builder` r0_0 front_st_west: 1 ops -> seq 27 (seams r0_0|r0_1, r0_0|r1_0, r0_0|r1_1)
- + 0.08s `cafe_builder` waiting at barrier 'bus_stop' to race the neighbour
- + 0.08s `plaza_builder` bus_shelter_east: seam r0_0|r1_0 is held by cafe_builder for another 10s; backing off
- + 0.09s `cafe_builder` r0_0 bus_shelter_west: 1 ops -> seq 28 (seams r0_0|r1_0)
- + 0.49s `cafe_builder` claimed r0_1
- + 0.50s `cafe_builder` r0_1 zones: 4 ops -> seq 4 (seams r0_0|r0_1, r0_1|r1_0, r0_1|r1_1)
- + 0.50s `cafe_builder` r0_1 shore_dr_west: 1 ops -> seq 5 (seams r0_1|r1_1)
- + 0.50s `cafe_builder` r0_1 yard: 6 ops -> seq 11
- + 0.50s `cafe_builder` done; released r0_0, r0_1
- + 0.53s `plaza_builder` r1_0 bus_shelter_east: 1 ops -> seq 22 (seams r0_0|r1_0) after 10 tries
- + 0.94s `plaza_builder` claimed r1_1
- + 0.94s `plaza_builder` r1_1 zones: 5 ops -> seq 5 (seams r0_0|r1_1, r0_1|r1_1, r1_0|r1_1, r1_1|r2_0, r1_1|r2_1)
- + 0.95s `plaza_builder` r1_1 roads: 3 ops -> seq 8 (seams r0_1|r1_1, r1_0|r1_1, r1_1|r2_1)
- + 0.95s `plaza_builder` r1_1 pier: 6 ops -> seq 14
- + 0.95s `plaza_builder` done; released r1_0, r1_1
- + 1.57s `campus_builder` claimed r2_1 after 16 tries
- + 1.58s `campus_builder` r2_1 zones: 4 ops -> seq 4 (seams r1_0|r2_1, r1_1|r2_1, r2_0|r2_1)
- + 1.58s `campus_builder` r2_1 shore_dr_east: 1 ops -> seq 5 (seams r1_1|r2_1)
- + 1.59s `campus_builder` r2_1 transit: 4 ops -> seq 9
- + 1.59s `campus_builder` crash-retry of 'transit': 4/4 ops already applied, nothing duplicated
- + 1.59s `campus_builder` done; released r2_0, r2_1

Preview: `/workspace/shared-tools/world_build/demo/demo_output/test_town_preview.png`
World: `/workspace/shared-tools/world_build/demo/demo_output/world`
Godot export: `/workspace/college-hacker-game/tools/world_build_godot/world_build`
