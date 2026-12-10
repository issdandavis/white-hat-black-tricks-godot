# White Hat, Black Tricks: ChoiceScript logic test report

- Seeds: 20 (first 0), random playthroughs each: 5, total playthroughs: 100
- Mutation under test: none (the real rules)
- Tags given: none (all filled from each seed)
- quicktest (every branch): 20/20 games passed
- randomtest (5 playthroughs each): 20/20 games passed
- Rule violations found: 0
- Backend/slice conformance checks: 34/34 passed
- Known issues in the slice/backend (real, documented, not blocking): 1
- Time: 3s
- **Result: PASS**

## Real problems found in the slice / backend (known issues)
- **INTRO_MARA_OFF_SCHEDULE** [KNOWN, low]: In the Moving Day cutscene Mara stays at the couch from about 17:39 to 21:00 while her schedule has her at the cafe counter and steps. Fine for a cutscene, but it must be a scripted override once the couch beat is playable.
  - Evidence: Mara is at the couch from 17:39 to 21:27 in the cutscene; schedule puts her at: ['cafe']
  - Where: godot_slice/scripts/intro.gd clock keyframes + npc_roster.gd Mara
  - Suggested fix: Add a Day-1 'moving_day' schedule override for Mara (landing 17:30-21:00) so the model and the world agree. The ChoiceScript tests already mark this beat as scripted.

## Rules checked (inside the game with *bug, and again from the trace)
- NPCs never follow Jules: an NPC is only shown where their own schedule puts them at that clock time (NPC_FOLLOWS_OR_TELEPORTS, NPC_OFF_SCHEDULE)
- Mara only appears where her schedule puts her at that hour (same checks; the Moving Day cameo is a marked, scripted exception)
- NPC lines come from the slice's schedule table, word for word (NPC_LINE_MISMATCH)
- Nobody is scheduled inside Jules's private apartment (NPC_IN_PRIVATE_HOME)
- The transit tool is only usable after the lab is passed, and the unlock matches the pass (TOOL_USED_WITHOUT_LAB, TOOL_UNLOCK_MISMATCH)
- A clue can only be found by running the tool, on logs that really contain it (CLUE_WITHOUT_TOOL, CLUE_NOT_IN_LOGS)
- No boarding after 23:45, and only when a bus is at the stop (BUS_BOARDED_AFTER_LAST, BUS_BOARDED_NO_BUS)
- The clock never runs backwards or past midnight (CLOCK_BACKWARDS, CLOCK_PAST_MIDNIGHT)
- First Fall only happens when athletic is 60+ and the person who takes the fall is at the landing by schedule (FIRST_FALL_NOT_ATHLETIC, FIRST_FALL_NO_WITNESS)
- Jules never punches down: every punch lands on a punch-up target, never a bystander (PUNCH_DOWN, PUNCH_ON_BYSTANDER)

## Coverage
- Story branches reached: 68/69
  - never reached: bench:race_lose
- ChoiceScript lines run at least once: 13207/17715 (74.6%); `*bug` lines that fired in a passing run: 0
- Tag values across the seeds:
  - time_of_day: afternoon=7, evening=6, morning=2, small_hours=5
  - location(start): apartment=2, arcade=5, bench=4, bus_stop=1, cafe=1, laundromat=5, noodle_bar=2
  - npcs_present(start): (nobody)=13, attendant=4, neighbor=3
  - athletic: high(>=60)=8, low(<60)=12
  - studious: high(>=60)=7, low(<60)=13
  - prankster: high(>=60)=10, low(<60)=10
  - reputation: neutral=10, punch_up=5, troublemaker=5
  - lab_passed: False=16, True=4
  - clue_found: False=20
  - registrar_pings: False=5, True=15
  - day1: False=11, True=9
  - rushes_tool: False=16, True=4
- Where the playthroughs ended:
  - clue_found=false: 87
  - clue_found=true: 13
  - ended by bus: 41
  - ended by walk: 59
  - first_fall=jules_slip: 19
  - first_fall=none: 71
  - first_fall=secondary: 10
  - lab_passed=false: 51
  - lab_passed=true: 49

## Tag adjustments (6; the generator keeps tags legal)
- seed 1: moving day happens in the afternoon: set time_of_day=afternoon
- seed 2: moving day happens in the afternoon: set time_of_day=afternoon
- seed 3: moving day is day 1, before any lab: set day1=false because lab_passed=true
- seed 13: moving day happens in the afternoon: set time_of_day=afternoon
- seed 16: moving day happens in the afternoon: set time_of_day=afternoon
- seed 17: moving day happens in the afternoon: set time_of_day=afternoon
