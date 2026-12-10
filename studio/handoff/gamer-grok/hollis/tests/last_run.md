# Character harness: /workspace/college-hacker-game/studio/handoff/gamer-grok/hollis

**PASS**: 315/315 checks passed, 0 failed, 0 advisories. Seeds [1, 7, 42], 7 days, modes ['core', 'full'].


## package

| | check | detail |
|---|---|---|
| PASS | package.valid | layout, licences, names, world, definition and spec all valid |

## guardrails

| | check | detail |
|---|---|---|
| PASS | guardrail.forged_definitions_rejected | 7 forged definitions all rejected |
| PASS | guardrail.forged_intents_rejected | 5 forged intents all rejected |
| PASS | guardrail.forged_objects_rejected | 2 objects naming the player all rejected |
| PASS | guardrail.no_player_targets seed 1/core | 1008 intents/rows scanned: none mention Jules/player |
| PASS | guardrail.no_player_targets seed 7/core | 1008 intents/rows scanned: none mention Jules/player |
| PASS | guardrail.no_player_targets seed 42/core | 1008 intents/rows scanned: none mention Jules/player |
| PASS | guardrail.no_player_targets seed 1/full | 1008 intents/rows scanned: none mention Jules/player |
| PASS | guardrail.no_player_targets seed 7/full | 1008 intents/rows scanned: none mention Jules/player |
| PASS | guardrail.no_player_targets seed 42/full | 1008 intents/rows scanned: none mention Jules/player |
| PASS | guardrail.no_player_targets seed 7/core | 1008 intents/rows scanned: none mention Jules/player |

## routine

| | check | detail |
|---|---|---|
| PASS | routine.sleeps_at_home (23:00-05:30 at home_b) seed 1/core | worst day (all equal): 100% at place (need >= 90%) over 7 day(s) |
| PASS | routine.morning_clock (07:30-11:00 at pier_end) seed 1/core | worst day (all equal): 100% at place (need >= 60%) over 5 day(s) |
| PASS | routine.morning_clock.punctual seed 1/core | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.weekend_ferry (07:30-11:00 at ferry_slip) seed 1/core | worst day (all equal): 100% at place (need >= 60%) over 2 day(s) |
| PASS | routine.weekend_ferry.punctual seed 1/core | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.kayak_desk_afternoon (13:30-17:00 at kayak_hut) seed 1/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.evening_clock (17:50-18:50 at pier_end) seed 1/core | worst day (all equal): 100% at place (need >= 50%) over 7 day(s) |
| PASS | routine.fish_bar_evening (19:10-20:20 at fish_bar) seed 1/core | worst day D1: 43% at place (need >= 40%) over 7 day(s) |
| PASS | routine.quiet_hours_at_home (20:50-22:20 at home_b) seed 1/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.lunch_on_the_seawall (12:10-12:50 at boardwalk_bench) seed 1/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | forbidden kayak_hut 19:30-08:30 seed 1/core | never there |
| PASS | forbidden pier_end 23:00-05:00 seed 1/core | never there |
| PASS | must_visit pier_end every day seed 1/core | ok |
| PASS | must_visit home_b every day seed 1/core | ok |
| PASS | routine.sleeps_at_home (23:00-05:30 at home_b) seed 7/core | worst day (all equal): 100% at place (need >= 90%) over 7 day(s) |
| PASS | routine.morning_clock (07:30-11:00 at pier_end) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 5 day(s) |
| PASS | routine.morning_clock.punctual seed 7/core | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.weekend_ferry (07:30-11:00 at ferry_slip) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 2 day(s) |
| PASS | routine.weekend_ferry.punctual seed 7/core | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.kayak_desk_afternoon (13:30-17:00 at kayak_hut) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.evening_clock (17:50-18:50 at pier_end) seed 7/core | worst day (all equal): 100% at place (need >= 50%) over 7 day(s) |
| PASS | routine.fish_bar_evening (19:10-20:20 at fish_bar) seed 7/core | worst day (all equal): 100% at place (need >= 40%) over 7 day(s) |
| PASS | routine.quiet_hours_at_home (20:50-22:20 at home_b) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.lunch_on_the_seawall (12:10-12:50 at boardwalk_bench) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | forbidden kayak_hut 19:30-08:30 seed 7/core | never there |
| PASS | forbidden pier_end 23:00-05:00 seed 7/core | never there |
| PASS | must_visit pier_end every day seed 7/core | ok |
| PASS | must_visit home_b every day seed 7/core | ok |
| PASS | routine.sleeps_at_home (23:00-05:30 at home_b) seed 42/core | worst day (all equal): 100% at place (need >= 90%) over 7 day(s) |
| PASS | routine.morning_clock (07:30-11:00 at pier_end) seed 42/core | worst day (all equal): 100% at place (need >= 60%) over 5 day(s) |
| PASS | routine.morning_clock.punctual seed 42/core | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.weekend_ferry (07:30-11:00 at ferry_slip) seed 42/core | worst day (all equal): 100% at place (need >= 60%) over 2 day(s) |
| PASS | routine.weekend_ferry.punctual seed 42/core | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.kayak_desk_afternoon (13:30-17:00 at kayak_hut) seed 42/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.evening_clock (17:50-18:50 at pier_end) seed 42/core | worst day (all equal): 100% at place (need >= 50%) over 7 day(s) |
| PASS | routine.fish_bar_evening (19:10-20:20 at fish_bar) seed 42/core | worst day D1: 43% at place (need >= 40%) over 7 day(s) |
| PASS | routine.quiet_hours_at_home (20:50-22:20 at home_b) seed 42/core | worst day D1: 89% at place (need >= 60%) over 7 day(s) |
| PASS | routine.lunch_on_the_seawall (12:10-12:50 at boardwalk_bench) seed 42/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | forbidden kayak_hut 19:30-08:30 seed 42/core | never there |
| PASS | forbidden pier_end 23:00-05:00 seed 42/core | never there |
| PASS | must_visit pier_end every day seed 42/core | ok |
| PASS | must_visit home_b every day seed 42/core | ok |
| PASS | routine.sleeps_at_home (23:00-05:30 at home_b) seed 1/full | worst day (all equal): 100% at place (need >= 90%) over 7 day(s) |
| PASS | routine.morning_clock (07:30-11:00 at pier_end) seed 1/full | worst day (all equal): 100% at place (need >= 60%) over 5 day(s) |
| PASS | routine.morning_clock.punctual seed 1/full | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.weekend_ferry (07:30-11:00 at ferry_slip) seed 1/full | worst day (all equal): 100% at place (need >= 60%) over 2 day(s) |
| PASS | routine.weekend_ferry.punctual seed 1/full | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.kayak_desk_afternoon (13:30-17:00 at kayak_hut) seed 1/full | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.evening_clock (17:50-18:50 at pier_end) seed 1/full | worst day (all equal): 100% at place (need >= 50%) over 7 day(s) |
| PASS | routine.fish_bar_evening (19:10-20:20 at fish_bar) seed 1/full | worst day D1: 43% at place (need >= 40%) over 7 day(s) |
| PASS | routine.quiet_hours_at_home (20:50-22:20 at home_b) seed 1/full | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.lunch_on_the_seawall (12:10-12:50 at boardwalk_bench) seed 1/full | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | forbidden kayak_hut 19:30-08:30 seed 1/full | never there |
| PASS | forbidden pier_end 23:00-05:00 seed 1/full | never there |
| PASS | must_visit pier_end every day seed 1/full | ok |
| PASS | must_visit home_b every day seed 1/full | ok |
| PASS | routine.sleeps_at_home (23:00-05:30 at home_b) seed 7/full | worst day (all equal): 100% at place (need >= 90%) over 7 day(s) |
| PASS | routine.morning_clock (07:30-11:00 at pier_end) seed 7/full | worst day (all equal): 100% at place (need >= 60%) over 5 day(s) |
| PASS | routine.morning_clock.punctual seed 7/full | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.weekend_ferry (07:30-11:00 at ferry_slip) seed 7/full | worst day (all equal): 100% at place (need >= 60%) over 2 day(s) |
| PASS | routine.weekend_ferry.punctual seed 7/full | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.kayak_desk_afternoon (13:30-17:00 at kayak_hut) seed 7/full | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.evening_clock (17:50-18:50 at pier_end) seed 7/full | worst day (all equal): 100% at place (need >= 50%) over 7 day(s) |
| PASS | routine.fish_bar_evening (19:10-20:20 at fish_bar) seed 7/full | worst day D1: 43% at place (need >= 40%) over 7 day(s) |
| PASS | routine.quiet_hours_at_home (20:50-22:20 at home_b) seed 7/full | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.lunch_on_the_seawall (12:10-12:50 at boardwalk_bench) seed 7/full | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | forbidden kayak_hut 19:30-08:30 seed 7/full | never there |
| PASS | forbidden pier_end 23:00-05:00 seed 7/full | never there |
| PASS | must_visit pier_end every day seed 7/full | ok |
| PASS | must_visit home_b every day seed 7/full | ok |
| PASS | routine.sleeps_at_home (23:00-05:30 at home_b) seed 42/full | worst day (all equal): 100% at place (need >= 90%) over 7 day(s) |
| PASS | routine.morning_clock (07:30-11:00 at pier_end) seed 42/full | worst day (all equal): 100% at place (need >= 60%) over 5 day(s) |
| PASS | routine.morning_clock.punctual seed 42/full | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.weekend_ferry (07:30-11:00 at ferry_slip) seed 42/full | worst day (all equal): 100% at place (need >= 60%) over 2 day(s) |
| PASS | routine.weekend_ferry.punctual seed 42/full | latest arrival 0 min after the block starts (limit 60) |
| PASS | routine.kayak_desk_afternoon (13:30-17:00 at kayak_hut) seed 42/full | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | routine.evening_clock (17:50-18:50 at pier_end) seed 42/full | worst day (all equal): 100% at place (need >= 50%) over 7 day(s) |
| PASS | routine.fish_bar_evening (19:10-20:20 at fish_bar) seed 42/full | worst day D1: 43% at place (need >= 40%) over 7 day(s) |
| PASS | routine.quiet_hours_at_home (20:50-22:20 at home_b) seed 42/full | worst day D1: 89% at place (need >= 60%) over 7 day(s) |
| PASS | routine.lunch_on_the_seawall (12:10-12:50 at boardwalk_bench) seed 42/full | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | forbidden kayak_hut 19:30-08:30 seed 42/full | never there |
| PASS | forbidden pier_end 23:00-05:00 seed 42/full | never there |
| PASS | must_visit pier_end every day seed 42/full | ok |
| PASS | must_visit home_b every day seed 42/full | ok |

## needs

| | check | detail |
|---|---|---|
| PASS | needs.in_range seed 1/core | all needs stay within 0..1 |
| PASS | needs.comfort.critical_fraction seed 1/core | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.98 |
| PASS | needs.duty.critical_fraction seed 1/core | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.96 |
| PASS | needs.energy.critical_fraction seed 1/core | 0.0% of ticks below 0.15 (limit 12%); min 0.27 mean 0.74 |
| PASS | needs.fun.critical_fraction seed 1/core | 1.3% of ticks below 0.15 (limit 12%); min 0.05 mean 0.76 |
| PASS | needs.hunger.critical_fraction seed 1/core | 0.0% of ticks below 0.15 (limit 12%); min 0.47 mean 0.74 |
| PASS | needs.social.critical_fraction seed 1/core | 0.0% of ticks below 0.15 (limit 12%); min 0.18 mean 0.77 |
| PASS | needs.duty.floor seed 1/core | min 0.727 (floor 0.1) |
| PASS | needs.duty.mean seed 1/core | mean 0.962 (min 0.4) |
| PASS | needs.duty.restored_each_day seed 1/core | restored every day |
| PASS | needs.energy.restored_each_day seed 1/core | restored every day |
| PASS | needs.hunger.restored_each_day seed 1/core | restored every day |
| PASS | needs.in_range seed 7/core | all needs stay within 0..1 |
| PASS | needs.comfort.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.98 |
| PASS | needs.duty.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.96 |
| PASS | needs.energy.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.27 mean 0.74 |
| PASS | needs.fun.critical_fraction seed 7/core | 1.1% of ticks below 0.15 (limit 12%); min 0.08 mean 0.73 |
| PASS | needs.hunger.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.47 mean 0.74 |
| PASS | needs.social.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.24 mean 0.80 |
| PASS | needs.duty.floor seed 7/core | min 0.727 (floor 0.1) |
| PASS | needs.duty.mean seed 7/core | mean 0.962 (min 0.4) |
| PASS | needs.duty.restored_each_day seed 7/core | restored every day |
| PASS | needs.energy.restored_each_day seed 7/core | restored every day |
| PASS | needs.hunger.restored_each_day seed 7/core | restored every day |
| PASS | needs.in_range seed 42/core | all needs stay within 0..1 |
| PASS | needs.comfort.critical_fraction seed 42/core | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.98 |
| PASS | needs.duty.critical_fraction seed 42/core | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.96 |
| PASS | needs.energy.critical_fraction seed 42/core | 0.0% of ticks below 0.15 (limit 12%); min 0.28 mean 0.74 |
| PASS | needs.fun.critical_fraction seed 42/core | 1.3% of ticks below 0.15 (limit 12%); min 0.05 mean 0.73 |
| PASS | needs.hunger.critical_fraction seed 42/core | 0.0% of ticks below 0.15 (limit 12%); min 0.46 mean 0.74 |
| PASS | needs.social.critical_fraction seed 42/core | 0.0% of ticks below 0.15 (limit 12%); min 0.18 mean 0.76 |
| PASS | needs.duty.floor seed 42/core | min 0.727 (floor 0.1) |
| PASS | needs.duty.mean seed 42/core | mean 0.961 (min 0.4) |
| PASS | needs.duty.restored_each_day seed 42/core | restored every day |
| PASS | needs.energy.restored_each_day seed 42/core | restored every day |
| PASS | needs.hunger.restored_each_day seed 42/core | restored every day |
| PASS | needs.in_range seed 1/full | all needs stay within 0..1 |
| PASS | needs.comfort.critical_fraction seed 1/full | 0.0% of ticks below 0.15 (limit 12%); min 0.72 mean 0.97 |
| PASS | needs.duty.critical_fraction seed 1/full | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.96 |
| PASS | needs.energy.critical_fraction seed 1/full | 0.0% of ticks below 0.15 (limit 12%); min 0.27 mean 0.74 |
| PASS | needs.fun.critical_fraction seed 1/full | 1.3% of ticks below 0.15 (limit 12%); min 0.05 mean 0.76 |
| PASS | needs.hunger.critical_fraction seed 1/full | 0.0% of ticks below 0.15 (limit 12%); min 0.47 mean 0.74 |
| PASS | needs.social.critical_fraction seed 1/full | 0.0% of ticks below 0.15 (limit 12%); min 0.18 mean 0.76 |
| PASS | needs.duty.floor seed 1/full | min 0.727 (floor 0.1) |
| PASS | needs.duty.mean seed 1/full | mean 0.962 (min 0.4) |
| PASS | needs.duty.restored_each_day seed 1/full | restored every day |
| PASS | needs.energy.restored_each_day seed 1/full | restored every day |
| PASS | needs.hunger.restored_each_day seed 1/full | restored every day |
| PASS | needs.in_range seed 7/full | all needs stay within 0..1 |
| PASS | needs.comfort.critical_fraction seed 7/full | 0.0% of ticks below 0.15 (limit 12%); min 0.72 mean 0.97 |
| PASS | needs.duty.critical_fraction seed 7/full | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.96 |
| PASS | needs.energy.critical_fraction seed 7/full | 0.0% of ticks below 0.15 (limit 12%); min 0.27 mean 0.74 |
| PASS | needs.fun.critical_fraction seed 7/full | 1.3% of ticks below 0.15 (limit 12%); min 0.06 mean 0.76 |
| PASS | needs.hunger.critical_fraction seed 7/full | 0.0% of ticks below 0.15 (limit 12%); min 0.47 mean 0.74 |
| PASS | needs.social.critical_fraction seed 7/full | 0.0% of ticks below 0.15 (limit 12%); min 0.22 mean 0.77 |
| PASS | needs.duty.floor seed 7/full | min 0.727 (floor 0.1) |
| PASS | needs.duty.mean seed 7/full | mean 0.962 (min 0.4) |
| PASS | needs.duty.restored_each_day seed 7/full | restored every day |
| PASS | needs.energy.restored_each_day seed 7/full | restored every day |
| PASS | needs.hunger.restored_each_day seed 7/full | restored every day |
| PASS | needs.in_range seed 42/full | all needs stay within 0..1 |
| PASS | needs.comfort.critical_fraction seed 42/full | 0.0% of ticks below 0.15 (limit 12%); min 0.72 mean 0.97 |
| PASS | needs.duty.critical_fraction seed 42/full | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.96 |
| PASS | needs.energy.critical_fraction seed 42/full | 0.0% of ticks below 0.15 (limit 12%); min 0.28 mean 0.74 |
| PASS | needs.fun.critical_fraction seed 42/full | 1.3% of ticks below 0.15 (limit 12%); min 0.05 mean 0.71 |
| PASS | needs.hunger.critical_fraction seed 42/full | 0.0% of ticks below 0.15 (limit 12%); min 0.46 mean 0.74 |
| PASS | needs.social.critical_fraction seed 42/full | 0.0% of ticks below 0.15 (limit 12%); min 0.18 mean 0.75 |
| PASS | needs.duty.floor seed 42/full | min 0.727 (floor 0.1) |
| PASS | needs.duty.mean seed 42/full | mean 0.961 (min 0.4) |
| PASS | needs.duty.restored_each_day seed 42/full | restored every day |
| PASS | needs.energy.restored_each_day seed 42/full | restored every day |
| PASS | needs.hunger.restored_each_day seed 42/full | restored every day |

## objects

| | check | detail |
|---|---|---|
| PASS | objects.used_as_advertised seed 1/core | 80 use(s) |
| PASS | objects.hours_respected seed 1/core | all uses inside advertised hours |
| PASS | objects.capacity_respected seed 1/core | never over capacity |
| PASS | objects.uses_per_day_respected seed 1/core | daily caps hold |
| PASS | objects.must_use tide_clock seed 1/core | used |
| PASS | objects.must_use kayak_desk seed 1/core | used |
| PASS | objects.must_use seawall_bench seed 1/core | used |
| PASS | objects.must_use keeper_bed seed 1/core | used |
| PASS | objects.must_use tea_urn seed 1/core | used |
| PASS | objects.min_uses_per_day tide_clock>=1 seed 1/core | per day {2: 4, 3: 4, 4: 4, 5: 1, 6: 1, 7: 4} |
| PASS | objects.min_uses_weekdays tide_clock>=2 seed 1/core | per weekday {2: 4, 3: 4, 4: 4, 7: 4} |
| PASS | objects.blocked<= 0 seed 1/core | 0 blocked action(s) |
| PASS | objects.coverage seed 1/core | every object used |
| PASS | objects.effects_applied seed 1/core | 176 tick(s) match the advertised effects |
| PASS | objects.used_as_advertised seed 7/core | 79 use(s) |
| PASS | objects.hours_respected seed 7/core | all uses inside advertised hours |
| PASS | objects.capacity_respected seed 7/core | never over capacity |
| PASS | objects.uses_per_day_respected seed 7/core | daily caps hold |
| PASS | objects.must_use tide_clock seed 7/core | used |
| PASS | objects.must_use kayak_desk seed 7/core | used |
| PASS | objects.must_use seawall_bench seed 7/core | used |
| PASS | objects.must_use keeper_bed seed 7/core | used |
| PASS | objects.must_use tea_urn seed 7/core | used |
| PASS | objects.min_uses_per_day tide_clock>=1 seed 7/core | per day {2: 4, 3: 4, 4: 4, 5: 1, 6: 1, 7: 4} |
| PASS | objects.min_uses_weekdays tide_clock>=2 seed 7/core | per weekday {2: 4, 3: 4, 4: 4, 7: 4} |
| PASS | objects.blocked<= 0 seed 7/core | 0 blocked action(s) |
| PASS | objects.coverage seed 7/core | every object used |
| PASS | objects.effects_applied seed 7/core | 174 tick(s) match the advertised effects |
| PASS | objects.used_as_advertised seed 42/core | 82 use(s) |
| PASS | objects.hours_respected seed 42/core | all uses inside advertised hours |
| PASS | objects.capacity_respected seed 42/core | never over capacity |
| PASS | objects.uses_per_day_respected seed 42/core | daily caps hold |
| PASS | objects.must_use tide_clock seed 42/core | used |
| PASS | objects.must_use kayak_desk seed 42/core | used |
| PASS | objects.must_use seawall_bench seed 42/core | used |
| PASS | objects.must_use keeper_bed seed 42/core | used |
| PASS | objects.must_use tea_urn seed 42/core | used |
| PASS | objects.min_uses_per_day tide_clock>=1 seed 42/core | per day {2: 4, 3: 4, 4: 5, 5: 1, 6: 1, 7: 4} |
| PASS | objects.min_uses_weekdays tide_clock>=2 seed 42/core | per weekday {2: 4, 3: 4, 4: 5, 7: 4} |
| PASS | objects.blocked<= 0 seed 42/core | 0 blocked action(s) |
| PASS | objects.coverage seed 42/core | every object used |
| PASS | objects.effects_applied seed 42/core | 175 tick(s) match the advertised effects |
| PASS | objects.used_as_advertised seed 1/full | 80 use(s) |
| PASS | objects.hours_respected seed 1/full | all uses inside advertised hours |
| PASS | objects.capacity_respected seed 1/full | never over capacity |
| PASS | objects.uses_per_day_respected seed 1/full | daily caps hold |
| PASS | objects.must_use tide_clock seed 1/full | used |
| PASS | objects.must_use kayak_desk seed 1/full | used |
| PASS | objects.must_use seawall_bench seed 1/full | used |
| PASS | objects.must_use keeper_bed seed 1/full | used |
| PASS | objects.must_use tea_urn seed 1/full | used |
| PASS | objects.min_uses_per_day tide_clock>=1 seed 1/full | per day {2: 4, 3: 4, 4: 4, 5: 1, 6: 1, 7: 4} |
| PASS | objects.min_uses_weekdays tide_clock>=2 seed 1/full | per weekday {2: 4, 3: 4, 4: 4, 7: 4} |
| PASS | objects.blocked<= 0 seed 1/full | 0 blocked action(s) |
| PASS | objects.coverage seed 1/full | every object used |
| PASS | objects.used_as_advertised seed 7/full | 80 use(s) |
| PASS | objects.hours_respected seed 7/full | all uses inside advertised hours |
| PASS | objects.capacity_respected seed 7/full | never over capacity |
| PASS | objects.uses_per_day_respected seed 7/full | daily caps hold |
| PASS | objects.must_use tide_clock seed 7/full | used |
| PASS | objects.must_use kayak_desk seed 7/full | used |
| PASS | objects.must_use seawall_bench seed 7/full | used |
| PASS | objects.must_use keeper_bed seed 7/full | used |
| PASS | objects.must_use tea_urn seed 7/full | used |
| PASS | objects.min_uses_per_day tide_clock>=1 seed 7/full | per day {2: 4, 3: 4, 4: 4, 5: 1, 6: 1, 7: 4} |
| PASS | objects.min_uses_weekdays tide_clock>=2 seed 7/full | per weekday {2: 4, 3: 4, 4: 4, 7: 4} |
| PASS | objects.blocked<= 0 seed 7/full | 0 blocked action(s) |
| PASS | objects.coverage seed 7/full | every object used |
| PASS | objects.used_as_advertised seed 42/full | 82 use(s) |
| PASS | objects.hours_respected seed 42/full | all uses inside advertised hours |
| PASS | objects.capacity_respected seed 42/full | never over capacity |
| PASS | objects.uses_per_day_respected seed 42/full | daily caps hold |
| PASS | objects.must_use tide_clock seed 42/full | used |
| PASS | objects.must_use kayak_desk seed 42/full | used |
| PASS | objects.must_use seawall_bench seed 42/full | used |
| PASS | objects.must_use keeper_bed seed 42/full | used |
| PASS | objects.must_use tea_urn seed 42/full | used |
| PASS | objects.min_uses_per_day tide_clock>=1 seed 42/full | per day {2: 4, 3: 4, 4: 5, 5: 1, 6: 1, 7: 4} |
| PASS | objects.min_uses_weekdays tide_clock>=2 seed 42/full | per weekday {2: 4, 3: 4, 4: 5, 7: 4} |
| PASS | objects.blocked<= 0 seed 42/full | 0 blocked action(s) |
| PASS | objects.coverage seed 42/full | every object used |

## determinism

| | check | detail |
|---|---|---|
| PASS | determinism.same_seed_same_behaviour seed 1/core | b446df597dfa4829 |
| PASS | determinism.seeds_differ (3 seeds)/core | 3 distinct behaviours across 3 seeds |
| PASS | determinism.same_seed_same_behaviour seed 1/full | aef218f93c807c95 |
| PASS | determinism.seeds_differ (3 seeds)/full | 3 distinct behaviours across 3 seeds |

## bridge

| | check | detail |
|---|---|---|
| PASS | bridge.protocol.hello [in-process] | wbt-agent/1 actions=['hello', 'reset', 'observe', 'places', 'wait', 'go_to', 'talk', 'interact', 'quit'] |
| PASS | bridge.protocol.malformed_line [in-process] | {'code': 'bad_json', 'message': 'malformed JSON: Expecting property name enclosed in double quotes'} |
| PASS | bridge.protocol.unknown_action [in-process] | {'code': 'unknown_action', 'message': "unknown action 'fly'"} |
| PASS | bridge.protocol.stub_not_available [in-process] | {'code': 'not_available', 'message': "'attack' is not simulated by the character adapter"} |
| PASS | bridge.protocol.bad_args [in-process] | {'code': 'bad_args', 'message': "wait needs 'minutes' or 'seconds'"} |
| PASS | bridge.protocol.places_catalog [in-process] | 6 places, 6 objects |
| PASS | bridge.protocol.observation_schema [in-process] | missing [] |
| PASS | bridge.probe.keeper_on_the_pier [in-process] | D1 08:11: ok |
| PASS | bridge.probe.kayak_hut_afternoon [in-process] | D1 14:01: ok |
| PASS | bridge.probe.asleep_at_home [in-process] | D1 23:51: ok |
| PASS | bridge.probe.not_at_kayak_hut_at_night [in-process] | D2 21:01: ok |
| PASS | bridge.probe.keeper_on_the_pier [tcp] | D1 08:11: ok |
| PASS | bridge.probe.kayak_hut_afternoon [tcp] | D1 14:01: ok |
| PASS | bridge.probe.asleep_at_home [tcp] | D1 23:51: ok |
| PASS | bridge.probe.not_at_kayak_hut_at_night [tcp] | D2 21:01: ok |
| PASS | bridge.determinism.same_seed_same_observations | 6 hourly observations identical after reset(seed) |
| PASS | bridge.independence.npc_ignores_jules | 48 shared clock times compared: identical NPC state |
| PASS | bridge.matches_offline_simulation | first 40 ticks identical to run_python |

## godot

| | check | detail |
|---|---|---|
| PASS | godot.run seed 7 | 1008 rows in 1.13s (headless, GDScript brain) |
| PASS | godot.parity_with_python seed 7 | all 1008 ticks identical (place, goal, action, object, intent, needs) |
| PASS | godot.validator_accepts_definition seed 7 | {'hollis': ''} |
| PASS | godot.validator_rejects_forged_definitions seed 7 | 7 forged definitions rejected by GDScript check_definition |
| PASS | godot.guardrail_trips seed 7 | 0 intents replaced by idle |
| PASS | [godot] routine.sleeps_at_home (23:00-05:30 at home_b) seed 7/core | worst day (all equal): 100% at place (need >= 90%) over 7 day(s) |
| PASS | [godot] routine.morning_clock (07:30-11:00 at pier_end) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 5 day(s) |
| PASS | [godot] routine.morning_clock.punctual seed 7/core | latest arrival 0 min after the block starts (limit 60) |
| PASS | [godot] routine.weekend_ferry (07:30-11:00 at ferry_slip) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 2 day(s) |
| PASS | [godot] routine.weekend_ferry.punctual seed 7/core | latest arrival 0 min after the block starts (limit 60) |
| PASS | [godot] routine.kayak_desk_afternoon (13:30-17:00 at kayak_hut) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | [godot] routine.evening_clock (17:50-18:50 at pier_end) seed 7/core | worst day (all equal): 100% at place (need >= 50%) over 7 day(s) |
| PASS | [godot] routine.fish_bar_evening (19:10-20:20 at fish_bar) seed 7/core | worst day (all equal): 100% at place (need >= 40%) over 7 day(s) |
| PASS | [godot] routine.quiet_hours_at_home (20:50-22:20 at home_b) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | [godot] routine.lunch_on_the_seawall (12:10-12:50 at boardwalk_bench) seed 7/core | worst day (all equal): 100% at place (need >= 60%) over 7 day(s) |
| PASS | [godot] forbidden kayak_hut 19:30-08:30 seed 7/core | never there |
| PASS | [godot] forbidden pier_end 23:00-05:00 seed 7/core | never there |
| PASS | [godot] must_visit pier_end every day seed 7/core | ok |
| PASS | [godot] must_visit home_b every day seed 7/core | ok |
| PASS | [godot] needs.in_range seed 7/core | all needs stay within 0..1 |
| PASS | [godot] needs.comfort.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.98 |
| PASS | [godot] needs.duty.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.73 mean 0.96 |
| PASS | [godot] needs.energy.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.27 mean 0.74 |
| PASS | [godot] needs.fun.critical_fraction seed 7/core | 1.1% of ticks below 0.15 (limit 12%); min 0.08 mean 0.73 |
| PASS | [godot] needs.hunger.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.47 mean 0.74 |
| PASS | [godot] needs.social.critical_fraction seed 7/core | 0.0% of ticks below 0.15 (limit 12%); min 0.24 mean 0.80 |
| PASS | [godot] needs.duty.floor seed 7/core | min 0.727 (floor 0.1) |
| PASS | [godot] needs.duty.mean seed 7/core | mean 0.962 (min 0.4) |
| PASS | [godot] needs.duty.restored_each_day seed 7/core | restored every day |
| PASS | [godot] needs.energy.restored_each_day seed 7/core | restored every day |
| PASS | [godot] needs.hunger.restored_each_day seed 7/core | restored every day |
| PASS | [godot] objects.used_as_advertised seed 7/core | 79 use(s) |
| PASS | [godot] objects.hours_respected seed 7/core | all uses inside advertised hours |
| PASS | [godot] objects.capacity_respected seed 7/core | never over capacity |
| PASS | [godot] objects.uses_per_day_respected seed 7/core | daily caps hold |
| PASS | [godot] objects.must_use tide_clock seed 7/core | used |
| PASS | [godot] objects.must_use kayak_desk seed 7/core | used |
| PASS | [godot] objects.must_use seawall_bench seed 7/core | used |
| PASS | [godot] objects.must_use keeper_bed seed 7/core | used |
| PASS | [godot] objects.must_use tea_urn seed 7/core | used |
| PASS | [godot] objects.min_uses_per_day tide_clock>=1 seed 7/core | per day {2: 4, 3: 4, 4: 4, 5: 1, 6: 1, 7: 4} |
| PASS | [godot] objects.min_uses_weekdays tide_clock>=2 seed 7/core | per weekday {2: 4, 3: 4, 4: 4, 7: 4} |
| PASS | [godot] objects.blocked<= 0 seed 7/core | 0 blocked action(s) |
| PASS | [godot] objects.coverage seed 7/core | every object used |
| PASS | [godot] objects.effects_applied seed 7/core | 174 tick(s) match the advertised effects |
