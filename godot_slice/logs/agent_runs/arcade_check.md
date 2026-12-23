# arcade_check

Wed Dec 09 2026, 11:03 PM PT · seed 1 · ports 19130/19131 + lab 19135 · Godot 4.7.2 headless

**ARCADE_CHECK PASS** (25/25) · **ARCADE_REPLAY_IDENTICAL** (4153 steps)

- [x] reset day1
- [x] obs.arcade idle at start: {'active': False, 'plays': 0, 'hi': {}, 'at_machine': False}
- [x] TuningDB defaults in obs: Dive Focus 78 -> parry window 0.22 (today's 0.22)
- [x] arcade_step before a start -> no_cabinet
- [x] unknown cabinet -> unknown_cabinet (only index.json ids load)
- [x] arcade_list -> ['parry_pulse']
- [x] parry_pulse default tuning = game values (0.18/0.22/0.25, buffer 0.15, hold 0.40)
- [x] arcade_start ok, obs.arcade active at tick 0 (state_hash 55ee208f6ab3..)
- [x] lock-step: every arcade_step advanced exactly `frames` ticks and obs.arcade.tick followed (1392 requests)
- [x] events flow through arcade_step: ['dodge', 'dodge_press', 'heavy', 'parry_press', 'perfect', 'run_end', 'tell_start']
- [x] arcade_stop -> score 8451, tier S, 30.00 s, won True
- [x] the finished run was recorded on its last step (new_high)
- [x] flags.arcade: plays 1, hi {'parry_pulse': 8451}
- [x] town clock / Jules / money untouched by a bridge run (07:30)
- [x] same seed + inputs -> same state_hash (5db11a4cfd23..)
- [x] second run counted (plays 2), recorded once
- [x] tuning applied (parry_window_s 0.04), ignored_keys ['bogus_knob']
- [x] tuned run has a different state_hash (score 6693 vs 8451)
- [x] save
- [x] pay:true charges the machine like [E]: $20 -> $19, needs {'energy': -2.0, 'fun': 20.0}
- [x] abandoned run counts a play (plays 4), hi unchanged (8451)
- [x] load restores flags.arcade (plays 3, hi {'parry_pulse': 8451})
- [x] tuning_db_check.gd: TUNING_DB_CHECK PASS (log arcade_check_tuning_db.log)
- [x] game copy == arcade_lab copy: same final state_hash for seed 7 (5db11a4cfd23.., lab score 8451)
- [x] copy B: all its checks pass too

## Notes
- run1 seed 7: score 8451 tier S 30.00s won True, 1392 requests, hash 5db11a4cfd233b7002e80817f2a6fe0a4d4ec7002f6ca4dd7628e968fabbb187
- tuned run (parry_window_s 0.04, the policy presses 0.05 s early so pulses get through): score 6693 tier S
